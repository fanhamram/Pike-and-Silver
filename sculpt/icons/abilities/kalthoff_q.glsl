//use abilities/kalthoff.glsl
// As fast as the lock will turn.
#define VIEW vec3(-.55, .42, .88)
#define SHIFT vec2(-.50, -.50)
#define ZOOM 1.06
Hit map(vec3 p) { Hit h = none(); vec3 q = p - vec3(0, .42, 0); trumpet(h, q, 2.2); add(h, box(p - vec3(0, -.98, -.17), vec3(.17, .80, .14), .09), WOOD, p); return h; }
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { forge(m, q, a); if (m == GOLD) { a.glow = vec3(.9, .40, .08) * sst(.20, .44, p.y) * .5; } if (m == HIDE) { a.c = vec3(.02); a.glow = vec3(2.2, 1.2, .35); } }
void before(vec2 u, inout vec3 c) {
	vec2 o = vec2(.31, .295), d = normalize(vec2(.80, .74)), s = vec2(d.y, -d.x); vec2 k = u - o; vec2 r = vec2(dot(k, s), dot(k, d)); vec2 f = fire(r + vec2(0, .04), .30, .62, 6.); c = mix(c, mix(flame(.35 + .65 * f.x), HUE * 1.3 + .3, .2), f.y); c += vec3(1.3, .95, .5) * burst(rot(.3) * (k - d * .06), 9., .42, .08) + vec3(.9, .6, .25) * .5 * exp(-dot(k, k) * 12.);
	for (int i = 2; i >= 0; i--) { float g = float(i); vec2 b = o + d * (.36 + .33 * g) + s * (.055 * (mod(g, 2.) * 2. - 1.)); float R = .135, e = length(u - b) - R; c += (HUE * .8 + .25) * streak(u, b, b - d * .55, .13); c = mix(c, mix(vec3(.10, .10, .13), vec3(.80, .82, .88), sst(.14, -.02, length(u - b - vec2(-.035, .045)))), sst(.012, -.012, e)); c *= mix(1., .15, sst(.024, .008, abs(e - .012))); }
}
