// The scythe he has for an arm, halfway through its sweep.
#define VIEW vec3(.10, .10, .10)
#define SHIFT vec2(.04, .02)
#define ZOOM .96
Hit map(vec3 p) {
	Hit h = none(); vec2 q = p.xy - vec2(.25, -.66); float outer = length(q) - 1.22, inner = length(p.xy - vec2(.05, -.77)) - 1.015; float blade = max(max(outer, -inner), p.x - .56); blade = max(blade, -p.y - .62);
	float th = .045 * sst(.0, .16, inner) + .003; add(h, ext(blade, p.z, th, .004) * .55, STEEL, p.yxz); float spine = max(max(abs(length(q) - 1.20) - .035, abs(p.z) - .070), max(p.x - .56, -p.x - .55)); add(h, spine * .7, IRON, p);
	vec3 s = p - vec3(.55, .42, 0); s.xy = rot(-.42) * s.xy; add(h, box(s - vec3(.02, .02, 0), vec3(.12, .17, .10), .03), IRON, s); add(h, cap(s, vec3(.02, .22, 0), vec3(.02, -1.9, 0), .085, .078), WOOD, s); for (int i = 0; i < 4; i++) { vec3 b = s - vec3(.02, -.20 - .075 * float(i), 0); b.xy = rot(.14) * b.xy; add(h, tor(b, .088, .040), ROPE, b); } return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == STEEL) { float inner = length(p.xy - vec2(.05, -.77)) - 1.015; a.c = mix(vec3(.85, .90, .98), a.c, sst(.02, .07, inner)); a.c = mix(a.c, vec3(.42, .19, .10), .6 * sst(.5, .7, fbm(p * 5.)) * sst(.05, .16, inner)); } }
void behind(vec2 u, inout vec3 c) { vec2 k = u - vec2(.30, -.62); float v = .5 + fbm(vec3(length(k) * 9., atan(k.x, k.y), 3.)); c += (HUE * 1.5 + .1) * v * swipe(k, 1.50, 1.75, -1.30, .62); c += vec3(1.3, .95, .6) * swipe(k, 1.48, 1.3, -1.25, .09); }
