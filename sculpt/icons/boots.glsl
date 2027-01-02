// One boot, its toe to the right (+x). Every pair in the shop starts from this.
float foot(vec3 p, float fat) {
	vec3 q = p; q.y += .02; float d = smin(ell(q - vec3(.40, -.60, 0), vec3(.34, .205, .225)), ell(q - vec3(.08, -.50, 0), vec3(.36, .29, .215)), .16); d = smin(d, ell(q - vec3(-.30, -.55, 0), vec3(.25, .28, .215)), .12); return smax(d - fat, -p.y - .76, .03);
}
float leg(vec3 p, float top, float r0, float r1) { vec3 q = p - vec3(-.20 - .05 * (p.y + .3), 0, 0); float h = (top + .50) * .5; q.y -= top - h; return cone(q * vec3(1., 1., 1.10), h, r0, r1, .02) * .88; }
float upper(vec3 p, float top, float r1) { return smin(foot(p, 0.), leg(p, top, .225, r1), .16); }
float mouth(vec3 p, float top, float r1) { vec3 q = p - vec3(-.20 - .05 * (top + .3), top, 0); return cone(q * vec3(1., 1., 1.10), .30, r1 * .80, r1 - .035, .02) * .88; }     // what to cut away at the top
float sole(vec3 p) {
	vec2 u = p.xz; float a = length(u * vec2(1., 1.18) - vec2(.38, 0)) - .315, b = length(u * vec2(1., 1.1) - vec2(-.30, 0)) - .255, c = box2(u - vec2(.05, 0), vec2(.38, .205), .05); float o = smin(smin(a, c, .1), b, .1);
	float s = ext(o, p.y + .80, .050, .015), heel = ext(max(b, u.x + .14), p.y + .90, .095, .015); return min(s, heel) * .9;
}
void boot(inout Hit h, vec3 p, float top, float r1, float skin, float under) { float u = max(upper(p, top, r1), -mouth(p, top, r1)); add(h, u, skin, p * 1.3); add(h, sole(p), under, p.yxz); }
float band(vec3 p, float y, float top, float r1, float w, float th) { return max(leg(p, top, .225, r1) - th, abs(p.y - y) - w) * .9; }      // a strap round the leg
float ankle(vec3 p, float w, float th) { vec3 q = p; q.xy = rot(.62) * (q.xy - vec2(-.10, -.40)); return max(upper(p, .3, .28) - th, abs(q.y) - w) * .85; }      // and one round the instep
