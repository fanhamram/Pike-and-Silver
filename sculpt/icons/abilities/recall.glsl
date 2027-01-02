// The way home.
#define VIEW vec3(-.26, .12, .0)
#define SHIFT vec2(.0, -.03)
#define ZOOM .90
Hit map(vec3 p) {
	Hit h = none(); vec3 m = vec3(abs(p.x), p.yz); add(h, box(m - vec3(.60, -.28, 0), vec3(.155, .56, .17), .03), STONE, p); add(h, box(m - vec3(.60, -.80, 0), vec3(.21, .09, .23), .03), STONE, p); add(h, box(m - vec3(.60, .27, 0), vec3(.20, .055, .21), .02), STONE, p);
	vec2 a = p.xy - vec2(0, .32); float w = .449, an = atan(a.x, a.y), i = floor(an / w + .5), b = an - i * w; float r = length(a); float v = max(abs(r - .60) - .165, abs(b) * r - w * .5 * r + .014); v = max(v, -a.y - .03); add(h, ext(v, p.z, .15, .03) * .85, STONE, p + i * 2.); vec2 k = a - vec2(0, .64); add(h, ext(max(box2(k, vec2(.13 + .35 * k.y, .20), .02), -1.), p.z, .20, .03) * .8, GOLD, p);
	for (int j = 0; j < 2; j++) { float f = float(j); add(h, box(p - vec3(0, -.94 - .10 * f, .12 + .14 * f), vec3(.92 + .14 * f, .055, .34 + .10 * f), .02), STONE, p + f * 3.); } return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { float d = length((p.xy - vec2(0, .0)) * vec2(1.3, .9)); a.glow += HUE * .55 * sst(.95, .45, d) * clamp(.3 - n.z * .2 + abs(n.x) * .8, 0., 1.); if (m == STONE) { a.c *= 1.05; } }
float door(vec2 u) { vec2 q = vec2(u.x + .04, u.y); return min(box2(q - vec2(0, -.30), vec2(.46, .62), .01), length(q - vec2(0, .32)) - .46); }
void behind(vec2 u, inout vec3 c) { vec2 k = u - vec2(-.04, .02); float r = length(k), a = atan(k.y, k.x), s = fbm(vec3(rot(-r * 7.) * k * 3.2, 2.)), l = sst(.42, .72, s); float d = sst(.03, -.03, door(u)); c = mix(c, HUE * (.55 + .9 * l) + .10 + (HUE * .7 + .9) * exp(-r * r * 9.) + vec3(.5) * l * l, d); c += HUE * .35 * exp(-max(door(u), 0.) * 4.) * (1. - d); }
void before(vec2 u, inout vec3 c) { for (int i = 0; i < 12; i++) { float f = float(i); vec2 o = vec2(1.1 * (hash(vec3(f, 1., 3.)) - .5), -.75 + 1.3 * hash(vec3(f, 2., 3.))); float r = .010 + .016 * hash(vec3(f, 3., 3.)); c += (HUE + .5) * 1.2 * sst(r, r * .3, length(u - o)) + HUE * .3 * exp(-dot(u - o, u - o) * 300.); } }
