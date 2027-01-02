//use boots.glsl
#define VIEW vec3(-.38, .22, .08)
#define SHIFT vec2(.02, .06)
#define ZOOM 1.06
float home2(vec2 p) { float d = min(box2(p - vec2(0, -.06), vec2(.105, .095), .005), tri2(p, vec2(-.175, .02), vec2(.175, .02), vec2(0, .175))); d = min(d, box2(p - vec2(.085, .11), vec2(.025, .06), .0)); return max(d, -box2(p - vec2(0, -.10), vec2(.032, .060), .005)); }
Hit map(vec3 p) {
	Hit h = none(); boot(h, p, .46, .31, LEATHER, HIDE); vec3 q = p - vec3(-.235, .47, 0); float w = noise(p * 11.) * .075 + noise(p * 24.) * .030; add(h, (tor(q * vec3(1., .80, 1.05), .300, .125) - w + .02) * .7, LINEN, p * .8);     // wool that spills over the top
	add(h, ankle(p, .050, .024), HIDE, p); vec3 b = p - vec3(.10, -.27, .215); b.xy = rot(.62) * b.xy; add(h, ell(b, vec3(.075, .075, .045)), GOLD, b); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	if (m == LEATHER) { float d = home2((p.xy - vec2(-.20, .05)) * vec2(1., 1.) * 1.02) + step(n.z, 0.); a.c = mix(a.c, vec3(.12, .30, .08), sst(.022, .012, d)); a.glow = vec3(.30, 1., .30) * (sst(.008, -.010, d) * 1.1 + .22 * exp(-max(d, 0.) * 22.)); }    // it knows the way home
	if (m == LINEN) { a.c = vec3(.78, .70, .54) * (.55 + .7 * noise(p * 24.)); }
}
