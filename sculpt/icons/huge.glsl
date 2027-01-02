#define VIEW vec3(.22, .04, -.55)
#define SHIFT vec2(.10, .02)
#define ZOOM .90
Hit map(vec3 p) {
	Hit h = none(); add(h, cyl(p - vec3(0, -.80, 0), .068, .92, .02), BLUE, p); for (int i = 0; i < 4; i++) { add(h, tor(p - vec3(0, -.10 - .32 * float(i), 0), .078, .036), GOLD, p); } float sp = sin(atan(p.x, p.z) * 2. + p.y * 22.); add(h, max(length(p.xz) - .070 - .016 * sst(.6, 1., sp), max(p.y + .06, -p.y - 1.6)) * .7, GOLD, p);
	vec3 o = p - vec3(0, .48, 0); add(h, length(o) - .290, GEM, o * 1.5); add(h, cone(p - vec3(0, .08, 0), .10, .07, .20, .03), GOLD, p);
	vec3 f = fan(o, 4.); float t; add(h, bez(f, vec3(0, -.36, .08), vec3(0, -.30, .52), vec3(0, .26, .44), .060, .050, t) * .9, GOLD, f); add(h, bez(f, vec3(0, .26, .44), vec3(0, .48, .38), vec3(0, .66, .10), .050, .030, t) * .9, GOLD, f);      // a crown closed over the stone
	add(h, tor(o - vec3(0, .02, 0), .455, .030), GOLD, o); add(h, length(f - vec3(0, .02, .49)) - .062, BLOOD, f); add(h, ell(o - vec3(0, .78, 0), vec3(.075, .15, .075)), GEM, o); add(h, tor(o - vec3(0, .66, 0), .07, .035), GOLD, o);
	vec3 w = vec3(abs(p.x), p.y - .14, p.z); for (int i = 0; i < 3; i++) { float k = float(i); vec3 e = w - vec3(.12, -.01 - .03 * k, 0); e.xy = rot(-.70 + .32 * k) * e.xy; e.y -= .5 * e.x * e.x; float l = .30 - .045 * k; add(h, ell(e - vec3(l, 0, 0), vec3(l, .058, .036)) * .8, GOLD, e.yxz * 2.); }   // wings
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == GEM) { float v = fbm(vec3(rot(q.y * 2.5) * q.xz * 2.2, q.y * 2.) + 5.); a.glow = mix(HUE * HUE * .30, HUE * 1.25 + .12, sst(.40, .72, v)); } if (m == BLUE) { a.c = vec3(.075, .03, .20); a.rough = .3; } }
vec4 haze(vec3 p) { vec3 o = p - vec3(0, .48, 0); float r = length(o); return vec4(HUE, 1.3 * exp(-r * r * 6.)); }
