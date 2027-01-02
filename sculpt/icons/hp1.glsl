#define VIEW vec3(-.28, .50, .0)
#define ZOOM .97
#define SHIFT vec2(.02, .08)
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(-.10, .12, -.30); q.xz = rot(-.35) * q.xz; float d = ell(q, vec3(.90, .48, .50)); d = smax(d, -q.y - .32, .1);
	for (int i = 0; i < 4; i++) { vec3 k = q - vec3(-.51 + .34 * float(i), .44, 0); k.xz = rot(.55) * k.xz; d = smax(d, -ell(k, vec3(.060, .13, .44)), .06); }   // slashed before it was baked
	add(h, d * .8, BREAD, q);
	vec3 c = p - vec3(.34, -.36, .50); c.xz = rot(-.5) * c.xz; float w = ext(tri2(c.xz, vec2(-.52, -.10), vec2(.44, -.36), vec2(.36, .34)), c.y, .215, .035);   // a wedge of cheese
	for (int i = 0; i < 6; i++) { float f = float(i); vec3 k = vec3(-.18 + .11 * f, .17 * sin(f * 2.4), .24 - .40 * fract(f * .41)); k.y = i % 2 == 0 ? .20 : k.y; k.z = i % 2 == 0 ? k.z * .5 : .14 + .022 * f; w = max(w, -(length(c - k) - .055 - .022 * fract(f * .7))); } add(h, w, WAX, c);
	vec3 a = p - vec3(-.55, -.30, .52); float ap = length(a * vec3(1., 1.06, 1.)) - .29; ap = smax(ap, -(length(a - vec3(0, .34, 0)) - .10), .12); add(h, ap * .9, HERB, a); float t; add(h, bez(a, vec3(0, .20, 0), vec3(0, .34, 0), vec3(.07, .42, 0), .018, .026, t), WOOD, a);   // and an apple
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	if (m == WAX) { a.c = vec3(.86, .46, .07) * (1. + .3 * (fbm(q * 5.) - .5)); a.glow = vec3(0); }
	if (m == BREAD) { float s = 0.; for (int i = 0; i < 4; i++) { vec3 k = q - vec3(-.51 + .34 * float(i), .44, 0); k.xz = rot(.55) * k.xz; s = max(s, sst(1.14, .96, length(k / vec3(.060, .13, .44)))); } a.c = mix(a.c * vec3(.80, .62, .45), vec3(.88, .66, .34), s) * (.85 + .5 * noise(q * 22.)); }
	if (m == HERB) { a.c = mix(vec3(.50, .030, .025), vec3(.62, .36, .05), sst(.45, .75, fbm(vec3(normalize(q.xz + .001) * 1.6, q.y * .7)) + .2 * sst(.1, .28, q.y))); a.rough = .22; }
}
