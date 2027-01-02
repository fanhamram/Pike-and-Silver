#define VIEW vec3(-.30, .42, .0)
#define SHIFT vec2(0, -.08)
#define ZOOM .92
float stick(vec3 p) { return min(cap(p, vec3(0, -1.0, 0), vec3(0, .62, 0), .050, .062), ell(p - vec3(0, .72, 0), vec3(.150, .19, .150))); }
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, -.34, .10); float r = length(q.xz), a = atan(q.x, q.z); add(h, cyl(q, .66 + .05 * cos(q.y * 2.6), .44, .03), CLOTH, q);
	add(h, cyl(q - vec3(0, .45, 0), .71, .03, .03), BONE, q); vec3 b = vec3(q.x, abs(q.y), q.z); add(h, max(cyl(b - vec3(0, .41, 0), .765, .075, .03), .70 - r), GOLD, q);
	float w = 2. * PI / 9., z = abs(mod(a, w) - w * .5) / (w * .5); add(h, max(length(vec2((z * .68 - .34 - q.y) * .62, r - .72)) - .028, abs(q.y) - .38) * .8, ROPE, q.yxz);   // the cords that pull it tight
	vec3 s = p - vec3(0, .14, -.62); s.yz = rot(.38) * s.yz; vec3 u = s; u.xy = rot(.60) * u.xy; add(h, stick(u - vec3(0, .12, .07)), WOOD, u); u = s; u.xy = rot(-.60) * u.xy; add(h, stick(u - vec3(0, .12, -.07)), WOOD, u);
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	if (m == BONE) { float r = length(q.xz); a.c = mix(a.c, vec3(.34, .03, .03), .85 * sst(.022, .012, abs(r - .50)) + .85 * sst(.02, .0, star2(rot(.2) * q.xz, .38, .17, 8.))); }
	if (m == WOOD) { a.c = mix(a.c, vec3(.34, .025, .02), sst(.50, .54, q.y) * sst(.0, .01, abs(q.y - .84))); }
}
