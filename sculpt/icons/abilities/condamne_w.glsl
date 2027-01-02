// A knight's helm in the flame, running off the edge of the shelf.
#define VIEW vec3(-.45, .10, .06)
#define SHIFT vec2(.10, -.02)
#define ZOOM .98
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, .10, 0); float a = atan(q.x, q.z); float front = exp(-a * a * 1.2); vec3 s = vec3(q.x, q.y, q.z * .90); float d = cone(s, .52, .48, .46, .04) ; d = min(d, cone(s - vec3(0, .62, 0), .11, .46, .33, .04)); d -= .05 * exp(-abs(a) * 9.) * step(0., q.z);
	float melt = -.42 - .22 * fbm(vec3(a * 2.2, 1., 3.)) - .34 * pow(max(sin(a * 3.5 + .6), 0.), 3.); d = smin(d, ell(q - vec3(0, -.62, 0), vec3(.62, .17, .58)), .16); d = max(d, -(length(q.xz) - .36) - 9. * step(.5, q.y));
	float slit = max(abs(q.y - .18) - .038, abs(abs(a) - .42) - .33); d = max(d, -max(slit, -q.z) * .8); add(h, d * .7, STEEL, q);
	add(h, max(max(abs(a) * .48 - .045, abs(q.y) - .58), max(cone(s, .52, .505, .485, .02), -q.z)) * .7, GOLD, q); add(h, max(max(abs(q.y - .30) - .040, cone(s, .52, .50, .48, .02)), abs(a) - 1.25) * .7, GOLD, q); add(h, max(length(q.xz) - .33, abs(q.y) - .5), HIDE, q);
	for (int i = 0; i < 6; i++) { float f = float(i), b = -1.3 + .52 * f, l = .18 + .26 * hash(vec3(f, 2., 2.)); vec3 o = vec3(sin(b) * .56, 0, cos(b) * .52); add(h, smin(cap(q, o + vec3(0, -.60, 0), o + vec3(0, -.62 - l, 0), .085, .035), length((q - o - vec3(0, -.66 - l, 0)) * vec3(1., .8, 1.)) - .070, .07) * .8, STEEL, q); } return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { float k = sst(.30, -.55, q.y + .35 * (fbm(p * 3.) - .5)); if (m == STEEL || m == GOLD) { a.c = mix(a.c, vec3(.25, .04, .01), k); a.metal *= 1. - .6 * k; a.glow = mix(vec3(.9, .10, .01), vec3(2., .85, .15), sst(.35, 1., k)) * k; if (m == STEEL && q.z > 0.) { float r = length(vec2(mod(q.x + .05, .10) - .05, mod(q.y + .05, .10) - .05)); a.c *= mix(1., .1, sst(.026, .018, r) * step(abs(abs(q.x) - .22), .11) * step(abs(q.y + .17), .16)); } } if (m == HIDE) { a.c = vec3(.01); a.glow = vec3(1.2, .35, .04) * sst(.5, -.3, q.y); } }
void behind(vec2 u, inout vec3 c) { vec2 f = fire(u + vec2(.1, .95), 1.05, 2.1, 4.); c *= .8; c = mix(c, flame(f.x * .62), f.y * .95); }
void before(vec2 u, inout vec3 c) { vec2 f = fire(u + vec2(-.05, 1.25), 1.15, .85, 8.); c = mix(c, flame(f.x * .9), f.y * .85); }
