//use abilities/piper.glsl
// The silver chanter, and the shriek that comes out of it.
#define VIEW vec3(.25, .10, 2.15)
#define SHIFT vec2(-.88, .54)
#define ZOOM .86
Hit map(vec3 p) {
	Hit h = none(); vec3 b = p - vec3(0, .20, 0); add(h, max(cone(b, 1.0, .135, .215, .02), -cyl(b - vec3(0, 1.0, 0), .15, .12, .01)), WOOD, p); vec3 e = p - vec3(0, 1.20, 0); float R = .20 + .36 * pow(clamp((e.y + .18) / .36, 0., 1.), 2.2); add(h, max(abs(length(e.xz) - R) - .035, abs(e.y) - .18) * .6, STEEL, p); add(h, tor(e - vec3(0, .18, 0), .565, .050), STEEL, p);
	for (int i = 0; i < 3; i++) { add(h, cyl(p - vec3(0, -.68 + .09 * float(i) + (i == 2 ? 1.5 : 0.), 0), .205 - .02 * float(i), .035, .02), i == 1 ? BONE : STEEL, p); } add(h, cap(p, vec3(0, -.8, 0), vec3(0, -1.5, 0), .13, .17), WOOD, p); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == WOOD) { a.c *= .55; for (int i = 0; i < 5; i++) { float r = length(vec2(p.x + .02, p.y - .78 + .27 * float(i))); if (p.z > 0.) { a.c = mix(a.c, vec3(.01), sst(.058, .046, r)); a.c = mix(a.c, vec3(.8, .8, .85), sst(.018, .008, abs(r - .068))); a.glow += HUE * .9 * sst(.05, .03, r); } } } }
void waves(vec2 u, inout vec3 c, float k0) { vec2 d = normalize(vec2(.84, -.54)), k = u - vec2(.98, -.60); float x = dot(k, d), y = dot(k, vec2(-d.y, d.x)), r = length(vec2(x, y)), a = atan(y, x); float fade = sst(.80, .55, abs(a)); for (int i = 0; i < 4; i++) { float R = .50 + .20 * float(i) + .012 * sin(a * 40.); c += (HUE * 1.1 + .25) * k0 * fade * sst(.062 - .006 * float(i), .018, abs(r - R)) * (1. - .16 * float(i)); } c += HUE * .30 * sst(.95, .0, abs(a)) * exp(-r * 1.6); }
void behind(vec2 u, inout vec3 c) { waves(u, c, .6); }
void before(vec2 u, inout vec3 c) { waves(u, c, .95); }
