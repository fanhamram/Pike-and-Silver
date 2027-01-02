//use leaf.glsl
#define VIEW vec3(-.28, .08, .10)
#define SHIFT vec2(.0, .02)
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, .08, 0); float r = length(q.xy); add(h, (ell(q, vec3(.50, .50, .20))), BLUE, q); add(h, torz(q, .525, .075), GOLD, q);
	vec3 s = fanz(q, 12.); add(h, length(s - vec3(0, .525, .075)) - .038, GOLD, s); add(h, torz(q - vec3(0, .68, 0), .085, .036), GOLD, q);
	float t; add(h, bez(p, vec3(0, .72, 0), vec3(-.05, .98, .03), vec3(-.50, 1.25, 0), .034, .034, t), CLOTH, p); add(h, bez(p, vec3(0, .72, 0), vec3(.05, .98, .03), vec3(.50, 1.25, 0), .034, .034, t), CLOTH, p);
	for (int i = 0; i < 3; i++) { float x = -.34 + .34 * float(i), y = i == 1 ? -.60 : -.48; vec3 k = p - vec3(x, y, 0); add(h, cap(k, vec3(0, .12, 0), vec3(0, -.06, 0), .020, .020), ROPE, k); add(h, length(k - vec3(0, -.05, 0)) - .062, CLOTH, k); vec3 f = k - vec3(0, -.33, 0); f.xy = rot(.5 * PI + (float(i) - 1.) * .25) * f.xy; add(h, leaf(f * vec3(-1., 1., 1.).xzy, .25, .085), BONE, f); }   // beads and feathers
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	if (m == BLUE) { float r = length(q.xy - vec2(.0, .0)); a.rough = .07; a.bump = 0.; vec3 deep = vec3(.01, .05, .42), c = mix(deep, vec3(.86, .90, .92), sst(.335, .325, r)); c = mix(c, vec3(.09, .42, .82), sst(.225, .215, r)); c = mix(c, vec3(.008, .010, .02), sst(.115, .105, r)); a.c = c; a.glow = c * .10; }   // an eye that looks back at evil
	if (m == BONE) { a.c = mix(vec3(.80, .78, .68), vec3(.05, .16, .30), sst(.02, .14, q.x)); }
}
