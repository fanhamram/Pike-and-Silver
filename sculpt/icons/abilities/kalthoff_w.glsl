//use abilities/kalthoff.glsl
// It aims for itself.
#define VIEW vec3(-.86, .20, .0)
#define SHIFT vec2(-.02, -.02)
#define ZOOM .98
Hit map(vec3 p) {
	Hit h = none(); for (int i = 0; i < 3; i++) { float a = i == 0 ? .86 - .35 : i == 1 ? .86 + 2.4 : .86 - 2.5; a = i == 0 ? -.25 : i == 1 ? 1.95 : -2.1; vec3 f = vec3(sin(a), 0, cos(a)), A = f * .08 + vec3(0, -.18, 0), B = f * .62 + vec3(0, -.94, 0); float d = cap(p, A, B, .088, .066); vec3 ax = normalize(B - A); float t = dot(p - A, ax), rr = length(p - A - ax * t); add(h, d, WOOD, vec3(rr, t, rr)); add(h, max(rr - .098, min(abs(t - .16) - .035, abs(t - .26) - .025)), STEEL, p); add(h, cap(p, mix(A, B, .88), mix(A, B, 1.10), .088, .006), STEEL, p); }
	add(h, cyl(p - vec3(0, -.16, 0), .150, .075, .03), GOLD, p); add(h, cyl(p - vec3(0, -.06, 0), .100, .05, .02), STEEL, p); vec3 y = vec3(abs(p.x), p.yz) - vec3(0, .20, 0); add(h, max(abs(length(vec2(y.x, y.y)) - .245) - .034, max(abs(y.z) - .060, y.y - .02)) * .9, STEEL, p);      // the yoke
	vec3 q = p - vec3(0, .24, .0); q.yz = rot(.10) * q.yz; vec3 b = vec3(q.x, q.z - .98, q.y); trumpet(h, vec3(b.x, b.y, b.z), .98); add(h, box(q - vec3(0, -.01, -.16), vec3(.13, .17, .25), .04), STEEL, q);      // the barrel looks along z
	vec3 g = vec3(q.y + .01, q.z + .17, abs(q.x) - .215); add(h, ext(cog2(g.xy, .245, 13., .042), g.z, .035, .012) * .8, GOLD, g); add(h, cap(q, vec3(-.26, -.01, -.17), vec3(.26, -.01, -.17), .05, .05), STEEL, q);
	vec3 o = q - vec3(0, .43, -.10); float fr = .090 + .17 * sst(-.20, .22, o.y); add(h, max(length(o.xz) - fr, abs(o.y) - .20) * .8, GOLD, o); add(h, tor(o - vec3(0, .20, 0), .245, .034), GOLD, o); for (int i = 0; i < 6; i++) { float a = float(i) * 1.047; add(h, length(o - vec3(.13 * sin(a), .215, .13 * cos(a))) - .085, BALL, o); } add(h, length(o - vec3(.0, .27, .0)) - .09, BALL, o);
	vec3 k = q - vec3(0, .03, -.56); add(h, cap(q, vec3(0, .03, -.40), vec3(0, .03, -.58), .034, .034), GOLD, q); add(h, length(vec2(length(vec2(abs(k.y) - .105, k.z + .09)) - .082, k.x)) - .030, GOLD, k);      // the key that winds it
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { forge(m, q, a); if (m == WOOD) { a.c = mix(vec3(.20, .09, .04), vec3(.42, .21, .10), fbm(vec3(q.x * 12., q.y * 2.5, 3.))); a.c = mix(a.c, vec3(.5, .05, .04), sst(.05, .03, abs(q.y - .56))); } }
void behind(vec2 u, inout vec3 c) { c += HUE * .16 * sst(-.70, -1.0, u.y); }
