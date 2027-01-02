// Loose powder, lit in the pan of his gun.
#define VIEW vec3(.10, .16, .10)
#define SHIFT vec2(.0, -.16)
#define ZOOM 1.02
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, -.34, 0); vec3 b = q - vec3(.0, .20, -.14); add(h, max(length(b.yz) - .165, abs(b.x) - 1.5), IRON, b.yxz); add(h, max(length(b.yz - vec2(-.30, .0)) - .165, abs(b.x) - 1.5), IRON, b.yxz); add(h, max(box(q - vec3(0, -.36, -.12), vec3(1.6, .20, .20), .08), -1e3), WOOD, q.yxz);
	float pl = smin(box2(q.xy - vec2(-.10, -.20), vec2(.62, .13), .12), length(q.xy - vec2(-.10, -.22)) - .20, .12); add(h, ext(pl, q.z - .13, .035, .015), STEEL, q); for (int i = 0; i < 3; i++) { add(h, ell(q - vec3(-.60 + .50 * float(i), -.20, .17), vec3(.045, .045, .03)), GOLD, q); }
	vec3 n = q - vec3(.16, .04, .24); add(h, max(max(ell(n, vec3(.22, .15, .17)), n.y - .02), -ell(n - vec3(0, .05, 0), vec3(.16, .11, .12))) * .8, BRONZE, n); add(h, ell(n - vec3(0, -.02, 0), vec3(.15, .035, .11)), SAND, n);
	float t; vec3 s = q - vec3(0, 0, .22); add(h, bez(s, vec3(-.42, -.22, 0), vec3(-.90, .20, 0), vec3(-.50, .48, 0), .060, .050, t), STEEL, s); add(h, bez(s, vec3(-.50, .48, 0), vec3(-.26, .58, 0), vec3(-.14, .36, .0), .050, .045, t), STEEL, s); add(h, box(s - vec3(-.13, .32, 0), vec3(.060, .075, .055), .02), BRONZE, s); add(h, bez(s, vec3(-.13, .34, 0), vec3(-.10, .20, 0), vec3(.02, .16, .0), .034, .028, t), ROPE, s); add(h, length(s - vec3(.03, .155, 0)) - .038, EMBER, s); add(h, length(s - vec3(-.42, -.22, 0)) - .085, GOLD, s); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == EMBER) { a.glow = vec3(1.8, .5, .05); } float r = length(p.xy - vec2(.16, -.2)); a.glow += (vec3(.9, .75, .6) + HUE * .3) * a.c * 1.6 * exp(-r * r * 3.) * clamp(n.y * .6 + .5, 0., 1.); }
void before(vec2 u, inout vec3 c) { vec2 k = u - vec2(.20, .0); float r = length(k); vec3 w = vec3(1.9, 1.6, 1.25); c += HUE * .9 * exp(-r * r * 2.2) * sst(-.5, .1, k.y); c += (HUE * 1.2 + .3) * burst(rot(.12) * k, 13., .95, .16) * sst(-.20, .05, k.y) ; c += w * burst(rot(.5) * k, 11., .58, .13) * sst(-.16, .04, k.y) + w * .9 * exp(-r * r * 16.); for (int i = 0; i < 16; i++) { float f = float(i), a = -1.5 + .2 * f; vec2 o = vec2(sin(a), cos(a)) * (.45 + .55 * hash(vec3(f, 2., 1.))); c += vec3(1.8, 1.2, .5) * sst(.024, .006, length(k - o)); } }
