#define VIEW vec3(-.25, .28, .10)
#define HUE vec3(1., .40, .08)
#define ZOOM 1.06
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, .06, 0); add(h, cyl(q - vec3(0, -.80, 0), .60, .085, .03), WOOD, q.yxz);
	for (int l = 0; l < 3; l++) { float y = -.47 + .42 * float(l), n = l == 2 ? 4. : 5.; vec3 k = q - vec3(0, y, 0); k.xz = rot(float(l) * .63 + .2) * k.xz; add(h, length(fan(k, n) - vec3(0, 0, l == 2 ? .27 : .36)) - .250, IRON, k); }   // iron balls, stacked
	float r = length(q.xz), th = atan(q.x, q.z), R = mix(.655, .10, sst(.18, .84, q.y)), s1 = abs(fract(th / (2. * PI) * 7. + q.y * .80) - .5), s2 = abs(fract(th / (2. * PI) * 7. - q.y * .80) - .5); float net = max(length(vec2((.5 - max(s1, s2)) * max(r, .1) * .85, r - R)) - .028, abs(q.y - .02) - .82); add(h, net * .5, ROPE, q.yxz);
	add(h, tor(q - vec3(0, .78, 0), .095, .050), CLOTH, q); add(h, tor(q - vec3(0, .71, 0), .100, .045), CLOTH, q); vec3 t = fan(q - vec3(0, .80, 0), 7.); add(h, cap(t, vec3(0, 0, .03), vec3(0, .19, .15), .030, .024), ROPE, t);   // the net is tied shut at the top
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == IRON) { a.glow += vec3(1., .22, .03) * sst(.52, .72, fbm(p * 3.1 + 9.)) * 1.3; } }
vec4 haze(vec3 p) { float v = fbm(vec3(p.x * 2.4, p.y * 1.7 - 4., p.z * 2.4)), r = length(p.xz); return vec4(mix(vec3(1., .10, .01), vec3(1., .50, .10), sst(.5, .7, v)), 2. * sst(.44, .66, v) * sst(1.15, .7, r) * step(p.z, .1) * sst(.9, -.2, p.y)); }
