#define VIEW vec3(.28, .44, .0)
#define HUE vec3(.82, .34, .95)
#define SHIFT vec2(0, .0)
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(0, .34, 0); float cup = smax(ell(q - vec3(0, .10, 0), vec3(.56, .62, .56)), q.y - .36, .03); cup = max(cup, -ell(q - vec3(0, .16, 0), vec3(.49, .58, .49))); add(h, cup * .85, GOLD, p); add(h, tor(q - vec3(0, .36, 0), .515, .040), GOLD, p);
	add(h, cyl(q - vec3(0, .21, 0), .475, .03, .01) + .006 * sin(length(q.xz) * 40.), BLOOD, q);
	add(h, cone(p - vec3(0, -.44, 0), .30, .12, .075, .02), GOLD, p); add(h, ell(p - vec3(0, -.34, 0), vec3(.165, .12, .165)), GOLD, p); add(h, tor(p - vec3(0, -.18, 0), .095, .036), GOLD, p); add(h, cone(p - vec3(0, -.80, 0), .10, .50, .11, .03), GOLD, p); add(h, cyl(p - vec3(0, -.91, 0), .53, .045, .025), GOLD, p);
	vec3 f = fan(q, 8.); add(h, ell(f - vec3(0, .17, .525), vec3(.075, .090, .055)), GEM, f); add(h, torz(vec3(f.x, (f.y - .17) * .85, f.z - .530), .086, .022), GOLD, f); vec3 g = fan(p - vec3(0, -.34, 0), 6.); add(h, length(g - vec3(0, 0, .155)) - .048, BLOOD, g);
	vec3 r = fan(q - vec3(0, -.20, 0), 12.); add(h, ell(r - vec3(0, .02, .46), vec3(.075, .19, .05)) * .7, GOLD, r); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == BLOOD && p.y > .4) { a.glow = vec3(.75, .02, .10) * (.45 + .8 * sst(.35, .7, fbm(q * 5.))); } if (m == GEM) { a.c = vec3(.16, .03, .34); a.glow = vec3(.16, .03, .38); } }
vec4 haze(vec3 p) {   // what it shares rises out of it
	vec3 q = p - vec3(0, .56, 0); float r = length(q.xz), w = .30 + .30 * q.y, v = fbm(vec3(rot(q.y * 4.) * q.xz * 4., q.y * 2.4)); return vec4(mix(vec3(1., .22, .42), vec3(.95, .70, 1.), sst(.2, .7, q.y)), 4.2 * sst(w, w * .2, r) * sst(.40, .66, v) * sst(-.02, .06, q.y) * sst(.9, .1, q.y)); }
