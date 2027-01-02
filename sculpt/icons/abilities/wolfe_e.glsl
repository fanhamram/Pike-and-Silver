//use abilities/wolfe.glsl
// The arm that is not his.
#define VIEW vec3(.10, .14, .52)
#define SHIFT vec2(.06, .04)
#define ZOOM .92
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(.0, -.06, 0); float d = ell(q - vec3(0, -.02, -.04), vec3(.36, .33, .19)); float t, cl = 1e3, tp;
	for (int i = 0; i < 4; i++) { float f = float(i) - 1.5, l = 1. - .07 * f * f; vec3 a = vec3(.19 * f, .16, .0), b = vec3(.285 * f, .50 * l, .16), e = vec3(.33 * f, .64 * l, .34); d = smin(d, smin(cap(q, a, b, .135, .110), cap(q, b, e, .115, .085), .03), .05); d = smin(d, ell(q - b - vec3(0, .02, .05), vec3(.115, .10, .10)), .03); cl = min(cl, bez(q, e, e + vec3(.05 * f, .22, .14), e + vec3(.09 * f, .36, -.02 + .10), .070, .004, t)); }
	vec3 a = vec3(-.28, -.08, .04), b = vec3(-.58, .10, .18), e = vec3(-.64, .26, .32); d = smin(d, smin(cap(q, a, b, .130, .105), cap(q, b, e, .110, .080), .03), .05); cl = min(cl, bez(q, e, e + vec3(-.04, .18, .12), e + vec3(.04, .32, .12), .064, .004, t));
	float ar = atan(q.x, q.z), y = q.y; float arm = cap(q, vec3(0, -.30, -.05), vec3(.0, -1.7, -.1), .255, .36); d = smin(d, arm, .12); float w = 2. * PI / 9.; for (int j = 0; j < 4; j++) { float yy = -.34 - .24 * float(j), b2 = ar + w * .5 * float(j), i = floor(b2 / w + .5), o = b2 - i * w, r = length(q.xz + vec2(0, .06)); float R = .24 + .03 * float(j); vec3 k = vec3(r * sin(o), q.y - yy, r * cos(o)); d = smin(d, cap(k, vec3(0, .10, R - .05), vec3(.02, -.24 - .08 * hash(vec3(i + 9., float(j), 2.)), R + .12), .095, .006), .03); }      // fur in tufts, one row over the next
	add(h, d * .7, FUR, q); add(h, cl * .9, NOSE, q); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == FUR) { float skin = sst(-.25, .0, q.y), v = fbm(vec3(q.x * 9., q.y * 2.4, q.z * 9.)); a.c = mix(mix(vec3(.10, .095, .11), vec3(.42, .40, .42), v), vec3(.11, .085, .095) * (.7 + .8 * v), skin); a.rough = mix(.8, .42, skin); a.metal = 0.; a.bump = .006; } if (m == NOSE) { a.c = mix(vec3(.16, .14, .15), vec3(.80, .74, .66), sst(.55, 1.0, q.y)); a.rough = .22; a.metal = 0.; } }
void behind(vec2 u, inout vec3 c) { vec2 k = rot(-.50) * (u - vec2(-.04, .06)); for (int i = 0; i < 4; i++) { float f = float(i) - 1.5; vec2 q = vec2(k.x - .42 * f, k.y + .06 * f * f) / vec2(1., 1.22 - .08 * f * f); float s = scratch(q, .135), e = scratch(q, .26); c += HUE * .9 * e; c = mix(c, HUE * .9 + 1.0, s); } }
