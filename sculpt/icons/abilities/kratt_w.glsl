//use abilities/kratt.glsl
// His face, coming apart on the wind.
#define VIEW vec3(-.24, .06, .10)
#define SHIFT vec2(-.14, -.10)
#define ZOOM .92
float gone(vec3 p) { vec3 k = vec3(p.x * 1.6, p.y * 7. + 1.2 * sin(p.x * 3.), 2.); return fbm(k) - .74 + .44 * sst(-.15, .62, p.x); }
Hit map(vec3 p) { Hit h = none(); float f; add(h, spade(p, f), STEEL, p); handle(h, p); float g = gone(p) * .28; h.d = max(h.d, g); return h; }
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { float f = spade2(p.xy); if (m == STEEL) { plate_(f, p, a); } a.glow += HUE * 1.3 * sst(-.16, .0, gone(p)); }
void behind(vec2 u, inout vec3 c) {
	for (int i = 0; i < 11; i++) { float f = float(i), y = -.92 + .19 * f, wob = .09 * sin(u.x * 3.2 + f * 1.7); float l = 1.1 + .5 * hash(vec3(f, 1., 9.)); c += (HUE * .95 + .05) * (.5 + .6 * hash(vec3(f, 3., 9.))) * streak(vec2(u.x, u.y - wob), vec2(-.15 + .3 * hash(vec3(f, 2., 9.)), y), vec2(l + .4, y), .075); }
}
