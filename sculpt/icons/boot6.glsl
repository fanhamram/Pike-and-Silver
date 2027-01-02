//use boots.glsl
#define VIEW vec3(-.34, .20, .06)
#define HUE vec3(1., .36, .14)
#define SHIFT vec2(.06, -.03)
#define ZOOM .98
Hit map(vec3 p) {
	Hit h = none(); boot(h, p, .70, .30, HIDE, IRON); vec3 q = p - vec3(-.25, .74, 0); float cuff = cone(q * vec3(1., 1., 1.08), .17, .31, .44, .02) * .85; cuff = max(cuff, -cone((q - vec3(0, .06, 0)) * vec3(1., 1., 1.08), .20, .25, .41, .02) * .85); add(h, cuff, CLOTH, p); add(h, tor((q - vec3(0, .165, 0)) * vec3(1., 1., 1.08), .425, .032) * .85, GOLD, p); add(h, tor((q - vec3(0, -.16, 0)) * vec3(1., 1., 1.08), .315, .030) * .85, GOLD, p);
	add(h, ankle(p, .055, .028), LEATHER, p); vec3 b = p - vec3(.10, -.27, .225); b.xy = rot(.62) * b.xy; add(h, star2(b.xy, .12, .06, 8.) > .5 ? 1e3 : max(star2(b.xy, .13, .07, 8.), abs(b.z) - .035) * .7, GOLD, b);
	float t; vec3 k = vec3(p.xy, abs(p.z)); add(h, bez(k, vec3(-.02, -.42, .235), vec3(-.50, -.46, .30), vec3(-.60, -.46, .035), .036, .036, t), GOLD, k); add(h, cap(k, vec3(-.56, -.46, .045), vec3(-.74, -.42, .045), .034, .030), GOLD, k);      // the spur
	vec3 w = p - vec3(-.78, -.415, 0); float s = star2(rot(.2) * w.xy, .265, .100, 8.); add(h, max(ext(s, w.z, .030, .012), -(length(w.xy) - .030)) * .75, GOLD, w); add(h, length(w) - .055, BLOOD, w); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == HIDE) { a.c *= .42; a.rough = .24; } }
