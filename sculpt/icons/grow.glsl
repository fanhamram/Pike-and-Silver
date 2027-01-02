//use skull.glsl
#define VIEW vec3(.0, .36, .0)
#define SHIFT vec2(0, .05)
float fang(vec3 p, float l) { float t; return bez(p, vec3(0), vec3(.03, -l * .6, .05), vec3(-.06, -l, .03), .075, .004, t); }
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, .14, -.42); float r = length(q.xz * vec2(1., 1.25)), b = max(abs(r - .84) - .034, abs(q.y) - .185) * .75; add(h, b, LEATHER, vec3(atan(q.x, q.z) * .8, q.y, r)); add(h, max(abs(r - .85) - .042, abs(abs(q.y) - .165) - .026) * .75, GOLD, q);
	vec3 s = p - vec3(0, .12, .36); add(h, skull(s / .62) * .62, BONE, s); vec3 k = vec3(abs(s.x), s.yz); float t; add(h, bez(k, vec3(.22, .25, -.05), vec3(.62, .30, .0), vec3(.60, .78, .12), .095, .008, t), HIDE, k);   // the skull of something with horns, for a buckle
	for (int i = 0; i < 3; i++) { float a = .62 + .36 * float(i); vec3 c = vec3(abs(q.x), q.yz) - vec3(.84 * sin(a), -.17, .67 * cos(a)); add(h, length(c) - .060, GOLD, c); add(h, fang(c - vec3(0, -.03, .02), .44 - .06 * float(i)), BONE, c); }   // and teeth from all the others
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == BONE) { vec3 s = (p - vec3(0, .12, .36)) / .62; vec3 k = vec3(abs(s.x), s.yz); float e = length((k - vec3(.185, .01, .36)) / vec3(.13, .12, .20)); a.glow += vec3(.16, 1., .22) * sst(1.1, .5, e) * .9; } }
