// In, off a helmet, and on to the next one.
#define VIEW vec3(.15, .35, .0)
#define SHIFT vec2(.0, .0)
const vec2 HIT = vec2(-.06, -.22), BALL = vec2(.62, .52);
Hit map(vec3 p) {
	Hit h = none(); add(h, (length(p - vec3(.62, .60, .0)) - .225) * .9, LEAD, p); vec3 q = p - vec3(-.10, -1.02, -.20); q.xy = rot(.14) * q.xy; float d = ell(q, vec3(.84, .80, .80)); d = smin(d, max(abs(q.x) - .045, ell(q, vec3(.90, .88, .88))), .05); d += .05 * exp(-pow(length(q - vec3(.06, .78, .15)) * 5., 2.)); add(h, d * .9, IRON, q);
	float b = q.y - .22; add(h, max(ell(q, vec3(.87, .83, .83)), abs(b) - .07) * .8, GOLD, q); float a = atan(q.x, q.z), k = (fract(a * 2.2) - .5) / 2.2; add(h, (length(vec3(k * .84, b, length(q.xz) - .815)) - .040) * .6, STEEL, q); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == IRON) { a.c *= 1.35; float r = length(q - vec3(.06, .80, .15)); a.glow = vec3(1.8, .9, .3) * exp(-r * r * 60.); } }
void behind(vec2 u, inout vec3 c) { vec2 o = BALL; c += (HUE * 1.5 + .15) * streak(u, o, HIT, .20) + vec3(1.1) * streak(u, o, HIT, .07); }
void before(vec2 u, inout vec3 c) { vec2 k = u - HIT; c += (HUE * 1.3 + .1) * streak(u, HIT, vec2(-1.1, 1.15), .15) + vec3(1.) * streak(u, HIT, vec2(-.85, .90), .05); c += vec3(1.5, .95, .45) * burst(rot(.2) * k, 11., .42, .07) + vec3(1.6) * burst(k, 7., .20, .05) + HUE * .5 * exp(-dot(k, k) * 14.);
	for (int i = 0; i < 10; i++) { float f = float(i), a = -1.4 + .30 * f; vec2 o = HIT + vec2(sin(a), cos(a)) * (.36 + .36 * hash(vec3(f, 1., 1.))); c += vec3(1.8, .9, .25) * sst(.026, .006, length(u - o)); } }
