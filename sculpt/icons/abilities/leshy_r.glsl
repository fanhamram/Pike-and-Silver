//use abilities/leshy.glsl
// The whole ground comes into flower at once.
#define VIEW vec3(.12, .02, .0)
#define SHIFT vec2(.0, -.04)
#define ZOOM .90
Hit map(vec3 p) {
	Hit h = none(); mushroom(h, p - vec3(.0, .46, -.05), .70, 1.35, .10); vec3 q = p - vec3(-.66, -.18, .25); q.xy = rot(-.22) * q.xy; mushroom(h, q, .38, .75, .10); q = p - vec3(.68, -.06, .18); q.xy = rot(.22) * q.xy; mushroom(h, q, .34, .85, -.10); mushroom(h, p - vec3(.28, -.52, .56), .22, .40, .04); mushroom(h, p - vec3(-.18, -.62, .60), .15, .30, .0); q = p - vec3(.98, -.60, .35); mushroom(h, q, .15, .3, -.05);
	add(h, ell(p - vec3(0, -1.06, .1), vec3(1.25, .26, .8)) - .12 * (fbm(p * 5.) - .3), HERB, p); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { mushy(m, q, p, a); if (m == HERB) { a.c *= .6; a.glow = HUE * .25 * sst(.5, .7, fbm(p * 6.)); } }
void before(vec2 u, inout vec3 c) { for (int i = 0; i < 24; i++) { float f = float(i); vec2 o = vec2(2.1 * (hash(vec3(f, 1., 4.)) - .5), 1.9 * (hash(vec3(f, 2., 4.)) - .42)); float r = .010 + .024 * hash(vec3(f, 3., 4.)); c += (HUE + .4) * 1.2 * sst(r, r * .3, length(u - o)) + HUE * .35 * exp(-dot(u - o, u - o) * 260.); } }
