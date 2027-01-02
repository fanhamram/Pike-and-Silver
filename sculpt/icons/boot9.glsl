//use boots.glsl
#define VIEW vec3(-.42, .22, .08)
#define SHIFT vec2(.0, .0)
#define ZOOM .98
#define RIM .45
Hit map(vec3 p) {
	Hit h = none(); float top = .60; float u = max(leg(p, top, .255, .33), -mouth(p, top, .33)); add(h, u, IRON, p); add(h, sole(p), IRON, p.yxz);
	for (int i = 0; i < 5; i++) { float k = float(i), x = .52 - .165 * k; float s = max(foot(p, .020 + .016 * k), max(x - .10 - p.x - .35 * (p.y + .6), p.x + .35 * (p.y + .6) - x - .16)); add(h, s * .8, STEEL, p); }      // plates that slide over each other
	add(h, max(foot(p, .03), p.x + .18) * .85, STEEL, p); add(h, tor((p - vec3(-.245, .60, 0)) * vec3(1., 1., 1.1), .335, .045) * .88, BRONZE, p); add(h, band(p, -.20, top, .33, .045, .060), BRONZE, p); add(h, band(p, .22, top, .33, .030, .030), BRONZE, p);
	vec3 k = p - vec3(.02, .50, 0); float front = max(leg(p - vec3(0, .12, 0), .72, .24, .36) - .045, -p.x - .12 + .25 * abs(p.y - .46)), cop = smax(front, abs(p.y - .46) - .34 + .9 * p.z * p.z, .03); add(h, max(cop, -mouth(p - vec3(0, .26, 0), .62, .36)) * .8, STEEL, p); add(h, cap(k, vec3(.10, -.02, 0), vec3(.56, .20, 0), .110, .004), STEEL, k); add(h, tor((k - vec3(.13, -.005, 0)).yxz, .115, .034), BRONZE, k);      // a knee plate with a horn
	add(h, cap(p, vec3(.60, -.62, 0), vec3(.98, -.52, 0), .100, .004), STEEL, p); vec3 z = vec3(p.xy, abs(p.z)); add(h, cap(z, vec3(.50, -.58, .16), vec3(.76, -.50, .40), .068, .004), STEEL, z); add(h, cap(z, vec3(-.24, .02, .27), vec3(-.30, .28, .50), .070, .004), STEEL, z); add(h, cap(z, vec3(-.24, .40, .29), vec3(-.32, .68, .52), .075, .004), STEEL, z); add(h, cap(p, vec3(-.44, -.50, 0), vec3(-.84, -.34, 0), .085, .004), STEEL, p); return h;
}
