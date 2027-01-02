//use abilities/leshy.glsl
// A puffball that has just gone off.
#define VIEW vec3(.1, .30, .0)
#define SHIFT vec2(.0, -.30)
#define ZOOM .92
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, -.20, 0); float d = length(q * vec3(1., 1.06, 1.)) - .54 - .03 * sin(q.x * 9.) * sin(q.z * 9.); float a = atan(q.x, q.z), hole = length(q.xz) - .20 - .05 * cos(a * 5.); d = smax(d, -max(hole, -q.y), .05); vec3 w = fan(vec3(q.x, q.y, q.z), 9.); for (int i = 0; i < 3; i++) { float y = .75 + .48 * float(i); vec3 o = vec3(0, cos(y), sin(y)) * .535; d = smin(d, length(w - o) - .050, .05); } add(h, d * .7, STALK, q);
	add(h, length(q) - .40, MAGIC, q); vec3 g = p - vec3(0, -.78, 0); add(h, ell(g, vec3(.80, .18, .6)) - .10 * (fbm(p * 5.) - .3), HERB, p); mushroom(h, p - vec3(.66, -.40, .30), .20, .34, .05); mushroom(h, p - vec3(-.68, -.50, .28), .16, .24, -.04); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { mushy(m, q, p, a); if (m == STALK && length(p.xz) < .6) { float v = fbm(q * 4.); a.c = mix(vec3(.62, .48, .34), vec3(.90, .80, .62), v); a.bump = .006; } if (m == HERB) { a.c *= .6; } }
void before(vec2 u, inout vec3 c) {
	float y = (u.y - .08) / 1.15, w = .16 + .85 * pow(clamp(y, 0., 1.), .6); vec2 k = u; k.x += .10 * sin(u.y * 5.); float v = fbm(vec3(k * 2.6 - vec2(0, 2.), 3.)), v2 = fbm(vec3(k * 6., 8.)); float d = sst(w, w * .35, abs(k.x) + .55 * (v - .5)) * sst(-.02, .15, y); float lump = sst(.34, .62, v * .7 + v2 * .3); c = mix(c, mix(HUE * .22 + .01, HUE * .95 + .14, lump), d * .9);
	for (int i = 0; i < 26; i++) { float f = float(i); vec2 o = vec2(1.9 * (hash(vec3(f, 1., 1.)) - .5), .0 + 1.05 * hash(vec3(f, 2., 1.))); float r = .012 + .026 * hash(vec3(f, 3., 1.)); c += (HUE + .5) * 1.1 * sst(r, r * .3, length(u - o)) + HUE * .25 * exp(-dot(u - o, u - o) * 300.); }
}
