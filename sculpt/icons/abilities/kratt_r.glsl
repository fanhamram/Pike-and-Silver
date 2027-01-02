//use abilities/kratt.glsl
// All of him in the air at once.
#define VIEW vec3(.0, .12, .0)
#define SHIFT vec2(.0, .0)
#define ZOOM .94
Hit map(vec3 p) {
	Hit h = none(); vec3 w = (p - vec3(-.60, .46, .2)) * 1.12; w.yz = rot(.45) * w.yz; w.xz = rot(.5) * w.xz; add(h, torz(w, .40, .055) * .9, WOOD, w * 2.); add(h, max(abs(length(w.xy) - .46) - .02, abs(w.z) - .06) * .8, IRON, w); vec3 s = fanz(w, 8.); add(h, cap(s, vec3(0), vec3(0, .40, 0), .034, .028), WOOD, s); vec3 hub = w.xzy; add(h, cyl(hub, .10, .11, .03), WOOD, w);      // his wheel
 vec3 k = p - vec3(.56, .52, .15); k.xy = rot(-.5) * k.xy; float ar = max(length(k.xy) - .48, -(length(k.xy - vec2(-.05, -.10)) - .42)); ar = max(ar, -k.y - .20); add(h, ext(ar, k.z, .026, .004) * .7, STEEL, k.yxz); add(h, cap(k, vec3(.44, -.12, 0), vec3(.50, -.52, 0), .050, .058), WOOD, k);                                // a sickle
	vec3 f = p - vec3(.62, -.36, .35); f.xy = rot(1.05) * f.xy; f.yz = rot(.2) * f.yz; vec3 g = vec3(abs(f.x), f.yz); float t; add(h, cap(g, vec3(0, -.2, 0), vec3(0, .58, 0), .030, .006), STEEL, g); add(h, bez(g, vec3(0, .05, 0), vec3(.20, .06, 0), vec3(.17, .56, 0), .032, .006, t) * .9, STEEL, g); add(h, cap(f, vec3(0, -.1, 0), vec3(0, -.70, 0), .045, .045), WOOD, f);                           // a pitchfork
	vec3 b = (p - vec3(-.40, -.46, .42)) * 2.0; b.xy = rot(-.55) * b.xy; Hit u = none(); float fl; add(u, spade(b, fl), LEAD, b); handle(u, b); u.d /= 1.9; if (u.d < h.d) { h = u; }                    // and his face
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == LEAD) { plate_(spade2(q.xy), q, a); } }
float funnel(vec2 u, out float r) { float y = (u.y + 1.02) / 2.0; r = .10 + .95 * pow(clamp(y, 0., 1.), 1.35); return u.x - .10 * sin(u.y * 3.4 + .6); }
void wind(vec2 u, inout vec3 c, float side) {
	float r, x = funnel(u, r); float k = clamp(x / r, -1., 1.), dip = sqrt(max(1. - k * k, 0.)) * r * .26 * side; float y = u.y + dip; float n = fbm(vec3(k * 1.1, y * 7., side * 5.)) * .6 + .4 * (.5 + .5 * sin(y * 19. + k * 2.)), lines = sst(.42, .68, n), e = sst(1.02, .95, abs(x) / r) * sst(-1.15, -.95, u.y), rim = sst(.60, 1., abs(x) / r);
	c = mix(c, side > 0. ? mix(HUE * .10, HUE * 1.25 + .10, lines * .9 + .25 * rim) : HUE * 1.3 + .12, e * (side > 0. ? .92 : lines * .75));
}
void behind(vec2 u, inout vec3 c) { c *= .55; wind(u, c, 1.); }
void before(vec2 u, inout vec3 c) { vec3 k = c; wind(u, k, -1.); c = mix(c, k, .26); }
