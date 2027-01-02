//use abilities/kalthoff.glsl
// Balls without an end: round and round, through the gun in the middle.
#define VIEW vec3(.0, .0, .20)
#define SHIFT vec2(.0, .0)
#define ZOOM .93
vec3 way(float t) { float k = .97 / (1. + .62 * sin(t) * sin(t)); return vec3(k * cos(t) * .98, k * sin(t) * cos(t) * 1.52, .17 * sin(t)); }
Hit map(vec3 p) {
	Hit h = none(); float rail = 1e3, d = 1e3; vec3 v = way(0.); for (int i = 1; i <= 48; i++) { vec3 w = way(float(i) / 48. * 2. * PI); rail = min(rail, cap(p, v, w, .088, .088)); v = w; } add(h, rail, BLUED, p);
	const float AT[10] = float[10](.18, .68, 1.13, 2.01, 2.46, 2.96, 3.60, 4.15, 5.27, 5.82); for (int i = 0; i < 10; i++) { d = min(d, length(p - way(AT[i]) - vec3(0, 0, .06)) - .150); } add(h, d, BALL, p);
	vec3 q = p - vec3(0, 0, .20); add(h, ext(cog2(q.xy, .27, 11., .055), q.z, .10, .02) * .8, GOLD, q); add(h, length(q - vec3(0, 0, .09)) - .105, GOLD, q); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { forge(m, q, a); if (m == GOLD) { a.glow = vec3(.10, .06, .01); } }
void behind(vec2 u, inout vec3 c) { c *= .8; c += HUE * .30 * exp(-dot(u, u) * 3.); }
