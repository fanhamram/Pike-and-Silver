//use abilities/piper.glsl
// The pipes themselves: a bag in his tartan, the three drones, and feet keeping time.
#define VIEW vec3(.20, .14, -.10)
#define SHIFT vec2(-.06, -.26)
#define ZOOM .76
Hit map(vec3 p) {
	Hit h = none(); vec3 b = p - vec3(.02, -.30, 0); float d = smin(ell(b, vec3(.70, .40, .36)), cap(b, vec3(-.45, .06, .02), vec3(-.86, .20, .05), .20, .12), .16); d += .012 * sin(b.x * 16. + 3. * b.y) * sst(.2, .5, abs(b.x)); add(h, d * .85, CLOTH, b);
	vec3 a = p - vec3(-.06, -.02, -.02); a.xy = rot(.05) * a.xy; pipe(h, a, 1.52, .105); a = p - vec3(.22, -.06, -.02); a.xy = rot(.26) * a.xy; pipe(h, a, 1.10, .095); a = p - vec3(.44, -.14, -.02); a.xy = rot(.56) * a.xy; pipe(h, a, 1.02, .090);
	float t; add(h, bez(p, vec3(-.10, 1.06, .09), vec3(.16, .66, .16), vec3(.40, .72, .10), .030, .030, t), ROPE, p); add(h, bez(p, vec3(.40, .72, .10), vec3(.66, .40, .16), vec3(.82, .46, .10), .030, .030, t), ROPE, p);
	a = p - vec3(-.40, -.52, .24); a.xy = rot(.35) * a.xy; add(h, cap(a, vec3(0, .1, 0), vec3(0, -.62, 0), .050, .070), STEEL, a); add(h, cone(a - vec3(0, -.68, 0), .06, .15, .07, .02), STEEL, a); a = p - vec3(-.80, -.08, .05); a.xy = rot(-.5) * a.xy; add(h, cap(a, vec3(0), vec3(0, .62, 0), .052, .040), WOOD, a); add(h, cyl(a - vec3(0, .08, 0), .085, .04, .02), BONE, a); add(h, cap(a, vec3(0, .58, 0), vec3(0, .72, 0), .05, .035), BONE, a); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == CLOTH) { a.c = tartan(q.xy * 2.1 + vec2(.1, .25) + .10 * q.z); a.rough = .85; a.glow = a.c * .12; } if (m == WOOD) { a.c *= .62; } if (m == ROPE) { a.c = vec3(.95, .55, .10); } }
void behind(vec2 u, inout vec3 c) { vec3 G = vec3(1., .70, .22); vec2 k = u - vec2(.05, -.50); float r = length(k), a = atan(k.x, k.y); c = mix(c, vec3(.20, .11, .03), .75); c += G * .55 * exp(-r * r * 1.1); for (int i = 0; i < 4; i++) { c += G * .55 * sst(.035, .012, abs(r - .62 - .30 * float(i))) * (1. - .18 * float(i)); } }
void before(vec2 u, inout vec3 c) { vec3 w = vec3(1.35, 1.05, .50); notes(u, c, w, vec2(-.74, .44), .095, -.15); notes(u, c, w, vec2(-.50, .62), .075, .10); notes(u, c, w, vec2(.84, -.62), .080, .15); }
