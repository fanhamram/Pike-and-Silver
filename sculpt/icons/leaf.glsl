float leaf(vec3 p, float l, float w) {   // lies flat along x, its stalk at the left end
	float x = clamp(p.x / l, -1., 1.), wd = w * sqrt(max(1. - x * x, 0.)) * (1. - .28 * x); float y = p.y + .22 * w * x * x - .25 * abs(p.z); vec2 e = vec2(abs(p.z) - wd, abs(y) - .020);
	float d = max(max(e.x, e.y), abs(p.x) - l); d = smin(d, length(vec2(p.y + .22 * w * x * x - .012, p.z)) - .020 + .010 * x + max(abs(p.x) - l * 1.15, 0.), .03); return d * .7;
}
