//use abilities/kalthoff.glsl
// One turn more than it was made for.
#define VIEW vec3(-.30, .20, .0)
#define SHIFT vec2(.0, .0)
#define ZOOM 1.0
Hit map(vec3 p) {
	Hit h = none(); vec3 b = p - vec3(0, 0, -.26); float r = length(b.xy), a = atan(b.x, b.y); add(h, ext(max(r - .86 - .085 * sst(-.35, .35, cos(a * 18.)), .68 - r) * .8, b.z, .09, .02), GOLD, b); add(h, ext(r - .74, b.z + .12, .03, .01), HIDE, b);
	float s = (r - .020) / .135 - a / 6.2832; float ring = abs(fract(s) - .5) * .135; add(h, max(max(ring - .024, abs(b.z + .02) - .10), max(r - .70, .10 - r)) * .7, STEEL + .2, b);      // the spring, white hot
	vec3 q = p; q.xy = rot(-.62) * q.xy; add(h, cap(q, vec3(0, 0, -.30), vec3(0, 0, .22), .095, .085), GOLD, q); vec3 k = vec3(abs(q.x) - .40, q.y, q.z - .24); float e = length(vec2(k.x, k.y * 1.02)); add(h, (length(vec2(e - .235, k.z * .85)) - .085) * .9, STEEL, q); add(h, box(q - vec3(0, 0, .22), vec3(.20, .075, .06), .04), STEEL, q); add(h, length(q - vec3(0, 0, .25)) - .135, STEEL, q); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { forge(m, q, a); if (m == HIDE) { a.c = vec3(.05, .02, .01); a.glow = vec3(.40, .10, .01) * sst(.80, .1, length(q.xy)); } if (m > STEEL && m < STEEL + .4) { float r = length(q.xy); a.c = vec3(.5, .3, .15); a.glow = mix(vec3(1.5, .80, .22), vec3(.85, .22, .03), sst(.10, .70, r)); a.metal = .5; } if (m == STEEL) { a.c = vec3(.34, .40, .55); a.rough = .22; } }
void before(vec2 u, inout vec3 c) { vec3 h = HUE * 1.25 + .30; for (int i = 0; i < 2; i++) { vec2 k = i == 0 ? u : -u; float a0 = .55; c += h * swipe(k, .80, a0 - 1.5, a0 + .25, .12) * .9; vec2 o = .80 * vec2(sin(a0 + .30), cos(a0 + .30)); vec2 e = rot(a0 + .30) * (k - o); c = mix(c, h * 1.1, sst(.012, -.012, tri2(e, vec2(-.03, .15), vec2(-.03, -.15), vec2(.24, 0.)))); } }
