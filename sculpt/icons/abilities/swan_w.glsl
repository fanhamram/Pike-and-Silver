//use abilities/swan.glsl
// Set down, and nothing gets past it.
#define VIEW vec3(-.26, .10, .0)
#define SHIFT vec2(.0, .02)
#define ZOOM .88
void stuck(inout Hit h, vec3 p, vec3 at, float lean, float up) { vec3 a = p - at; a.yz = rot(-1.15 + up) * a.yz; a.xy = rot(lean) * a.xy; add(h, cap(a, vec3(0, -.05, 0), vec3(0, .72, 0), .026, .024), WOOD, a); vec3 v = fan(a - vec3(0, .62, 0), 3.); add(h, max(max(abs(v.x) - .012, abs(v.y) - .14), v.z - .105 + .22 * max(v.y, 0.)) * .7, CLOTH, v); }
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, .06, 0); pavise(h, q); stuck(h, q, vec3(-.38, .62, .08), -.55, .35); stuck(h, q, vec3(.40, .28, .06), .60, .25); stuck(h, q, vec3(-.38, -.34, .08), -.75, .15);
	float r = length(p.xz * vec2(.8, 1.)); float g = (p.y + .90 - .16 * exp(-r * r * 2.2) - .10 * (fbm(p * 5.) - .5)) * .6; add(h, max(g, r - 1.5), HIDE, p * 2.); for (int i = 0; i < 6; i++) { float f = float(i); vec3 o = vec3(-.85 + .34 * f, -.82, .32 + .2 * sin(f * 3.)); add(h, (ell(p - o, vec3(.12, .08, .10)) - .05 * (fbm(p * 9. + f) - .5)) * .7, STONE, p * 2. + f); } return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == PAPER) { arms(q, a); } if (m == HIDE) { a.rough = .95; a.glow = HUE * .5 * sst(.9, .2, length(p.xz)) * (.3 + fbm(p * 8.)); } }
void behind(vec2 u, inout vec3 c) { vec2 k = u * vec2(1., .84) - vec2(0, .02); float r = length(k); c += (HUE * 1.3 + .1) * sst(.045, .0, abs(r - .98)) + HUE * .55 * sst(.98, .5, r) * .5 + HUE * .5 * sst(.25, .0, abs(r - .96)); }
