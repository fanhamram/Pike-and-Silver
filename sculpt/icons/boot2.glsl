//use boots.glsl
#define VIEW vec3(-.45, .24, .10)
#define SHIFT vec2(.02, .0)
Hit map(vec3 p) {
	Hit h = none(); boot(h, p, .62, .30, CLOTH, HIDE); vec3 q = p - vec3(-.245, .66, 0); float cuff = cone(q * vec3(1., 1., 1.08), .15, .30, .46, .02) * .85; cuff = max(cuff, -cone((q - vec3(0, .06, 0)) * vec3(1., 1., 1.08), .18, .24, .43, .02) * .85); add(h, cuff, LEATHER, p); add(h, tor((q - vec3(0, .145, 0)) * vec3(1., 1., 1.08), .445, .030) * .85, GOLD, p);    // a wide turned-down top, as fencers wore them
	add(h, band(p, .47, .62, .30, .040, .030), HIDE, p); add(h, ankle(p, .060, .026), HIDE, p); vec3 b = p - vec3(.10, -.27, .215); b.xy = rot(.62) * b.xy; b.yz = rot(-.25) * b.yz; add(h, max(box(b, vec3(.105, .105, .035), .03), -box(b, vec3(.055, .055, .2), .02)), GOLD, b); add(h, length(p - vec3(-.02, .47, .275)) - .055, GOLD, p); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == CLOTH) { a.c = vec3(.34, .028, .030) * (1. + .9 * (fbm(q * 4.) - .5)); a.rough = .38; } }
