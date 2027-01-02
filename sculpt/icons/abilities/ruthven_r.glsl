//use abilities/ruthven.glsl
// Two hearts change places: a full one and one that is nearly out.
#define VIEW vec3(.0, .0, .0)
#define ZOOM .92
Hit map(vec3 p) {
	Hit h = none(); vec3 a = p - vec3(.42, .26, .10); a.xy = rot(-.20) * a.xy; add(h, heart(a, .80, .50), BLOOD, a); vec3 b = p - vec3(-.50, -.42, .0); b.xy = rot(.18) * b.xy; float crack = .035 * sst(.05, .0, abs(b.x + .10 * sin(b.y * 13.) * .6) - .012); add(h, heart(b, .62, .46) + crack, STONE, b); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == BLOOD) { a.c = vec3(.62, .02, .05) * (1. + .4 * (fbm(q * 3.) - .5)); a.glow = vec3(.22, .0, .015); a.rough = .16; } if (m == STONE) { a.c = mix(vec3(.50, .54, .68), vec3(.22, .23, .33), sst(.4, .7, fbm(q * 5.))); } }
float head(vec2 u, vec2 o, float a) { vec2 q = rot(a) * (u - o); return sst(.015, -.015, tri2(q, vec2(-.24, -.12), vec2(.24, -.12), vec2(0, .27))); }
void behind(vec2 u, inout vec3 c) { c += (HUE * 1.3 + vec3(.0, .02, .12)) * (swipe(u, 1.04, -1.45, .22, .26) + swipe(u, 1.04, 1.69, 3.36, .26)); }
void before(vec2 u, inout vec3 c) {
	float a = head(u, vec2(sin(.28), cos(.28)) * .92, 1.87), b = head(u, -vec2(sin(.28), cos(.28)) * .92, 1.87 + PI); c = mix(c, HUE * 1.5 + .2, max(a, b));
	for (int i = 0; i < 6; i++) { float f = float(i), t = fract(f / 6. + .1), y = sin(t * PI); vec2 o = mix(vec2(.30, .05), vec2(-.34, -.10), t) + vec2(.10, .14) * y; c = mix(c, vec3(.95, .05, .10), sst(.050, .034, length(u - o) - .014 * y)); }
}
