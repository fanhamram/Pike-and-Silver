//use abilities/osman.glsl
// A grave that did not hold.
#define VIEW vec3(.10, .16, -.06)
#define SHIFT vec2(.02, -.04)
#define ZOOM .98
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(.16, -.04, .12); q.xy = rot(.10) * q.xy; add(h, bones(q / 1.20, .62) * 1.20, BONE, q); float g = ell(p - vec3(.05, -1.02, .05), vec3(1.15, .48, .75)) - .20 * (fbm(p * 3.6) - .45); g = smin(g, length(p - vec3(-.30, -.60, .42)) - .15, .08); g = smin(g, length(p - vec3(.46, -.62, .40)) - .13, .08); add(h, g * .7, HIDE, p * 1.4);
	for (int i = 0; i < 5; i++) { float f = float(i); vec3 o = vec3(-.55 + .30 * f, -.30 + .28 * hash(vec3(f, 1., 7.)), .25); add(h, (length(p - o) - .030 - .035 * hash(vec3(f, 3., 7.)) - .05 * (fbm(p * 12.) - .5)) * .7, HIDE, p * 2. + f); }
	vec3 s = (p - vec3(-.72, -.16, -.42)) * 1.12; s.xy = rot(-.20) * s.xy; add(h, box(s, vec3(.20, .62, .075), .04), STONE, s); add(h, cyl(s - vec3(0, .68, 0), .13, .07, .03), STONE, s); add(h, cone(s - vec3(0, .96, 0), .24, .19, .15, .05), STONE, s); add(h, ell(s - vec3(0, .78, 0), vec3(.23, .10, .20)), STONE, s); return h;    // a headstone with the cap of the corps on it
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { dead(m, q, p, a); if (m == STONE) { a.c *= .8; float l = abs(fract(p.y * 7. + .2 * sin(p.x * 40.)) - .5); a.c *= mix(1., .55, sst(.30, .42, l) * step(p.y, .35) * step(.3, n.z)); } if (m == HIDE) { a.c *= .8; a.glow = HUE * .5 * sst(.55, .10, length(p.xz - vec2(.10, .2))) * sst(-.75, -.5, p.y); } }
void behind(vec2 u, inout vec3 c) { float r = length((u - vec2(.1, -.2)) * vec2(1.3, .8)); c += HUE * .8 * exp(-r * r * 2.6); }
