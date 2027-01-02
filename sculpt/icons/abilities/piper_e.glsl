//use abilities/piper.glsl
// A Highland shoe with one sole, in the middle of a leap.
#define VIEW vec3(-.55, .16, .42)
#define SHIFT vec2(.08, .04)
#define ZOOM 1.0
Hit map(vec3 p) {
	Hit h = none(); vec3 s = vec3(p.xy, p.z); float t; float leg = cap(s, vec3(-.38, .05, 0), vec3(-.46, 1.5, 0), .215, .33); add(h, leg, LINEN, s);
	float f = smin(ell(s - vec3(-.34, -.22, 0), vec3(.29, .27, .235)), bez(s, vec3(-.20, -.22, 0), vec3(.30, -.18, 0), vec3(.82, -.40, 0), .235, .105, t), .12); f = smax(f, -(s.y + .48 - .10 * s.x * s.x * step(0., s.x) * -1.), .05); float open = ell(s - vec3(-.30, .10, 0), vec3(.34, .20, .20)); add(h, max(f, -open + .0) * .85, LEATHER, s); add(h, max(abs(open) - .030, abs(f) - .030) * .8, HIDE, s);
	add(h, max(abs(s.y + .47) - .035, max(f - .035, -1.)) * .8, HIDE, s); for (int i = 0; i < 4; i++) { float x = .06 + .13 * float(i); vec3 q = s - vec3(x, -.02 - .055 * float(i), 0); add(h, cap(q, vec3(-.02, .03, .14), vec3(.08, .02, -.14), .022, .022), ROPE, q); add(h, cap(q, vec3(.08, .02, .14), vec3(-.02, .03, -.14), .022, .022), ROPE, q); }
	add(h, bez(s, vec3(-.14, .10, .20), vec3(-.05, .42, .34), vec3(.14, .22, .30), .026, .020, t), ROPE, s); add(h, bez(s, vec3(-.14, .10, .20), vec3(-.02, -.08, .36), vec3(.16, .00, .34), .026, .020, t), ROPE, s);
	float y = .74; add(h, tor(vec3(s.x + .43, s.y - y, s.z), .285, .060), SAND, s); add(h, bez(s, vec3(-.25, .74, .2), vec3(-.08, .62, .34), vec3(-.06, .36, .32), .045, .012, t), SAND, s); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == LINEN) { vec2 k = vec2(atan(q.z, q.x + .42) * 2.0, q.y * 2.6); k = rot(.785) * k; float c = sst(-.06, .06, sin(k.x * 6.283 * .7) * sin(k.y * 6.283 * .7)); a.c = mix(vec3(.62, .16, .05), vec3(.86, .74, .52), c); } if (m == LEATHER) { a.c *= 1.15; } }
void behind(vec2 u, inout vec3 c) { for (int i = 0; i < 3; i++) { float f = float(i); c += (HUE * 1.0 + .15) * (1. - .22 * f) * swipe(rot(.5 * f) * (u - vec2(.05, -.05)), .62 + .22 * f, 3.3 - .5 * f, 7.6 - .4 * f, .15 - .03 * f); } }
void before(vec2 u, inout vec3 c) { for (int i = 0; i < 4; i++) { float y = -.55 + .22 * float(i) + .03; c += (HUE * .9 + .25) * .9 * streak(u, vec2(-.52 - .05 * float(i), y - .10), vec2(-1.25, y - .36), .045); } notes(u, c, HUE * .5 + .85, vec2(.66, .46), .085, -.2); notes(u, c, HUE * .5 + .85, vec2(.84, .20), .065, .15); }
