//use abilities/piper.glsl
// One of the fairies, dancing in the ring.
#define VIEW vec3(.10, .05, -.10)
#define SHIFT vec2(.02, .16)
#define ZOOM .84
Hit map(vec3 p) {
	Hit h = none(); float t; vec3 m = vec3(abs(p.x), p.yz);
	for (int i = 0; i < 2; i++) { float a = i == 0 ? .88 : 1.95; vec3 w = m - vec3(.06, .16, -.16); w.xy = rot(a) * w.xy; float L = i == 0 ? 1.06 : .74; float u = clamp(w.y / L, 0., 1.); float wide = (i == 0 ? .25 : .20) * sin(pow(u, 1.5) * 3.1416) + .012; add(h, max(ell(vec3(w.x, 0., 0.), vec3(wide, 1., 1.)) , max(abs(w.z) - .018, max(-w.y, w.y - L))) * .7, ICE, vec3(w.x / wide, u, float(i))); }
	float body = smin(ell(p - vec3(0, .10, 0), vec3(.125, .20, .10)), cap(p, vec3(0, .25, 0), vec3(0, .36, 0), .05, .05), .05); add(h, body, CLOTH, p);
	vec3 k = p - vec3(0, -.02, 0); float an = atan(k.x, k.z), pet = abs(sin(an * 4.)); float R = .10 + .42 * pow(clamp(-k.y / .42, 0., 1.), .7); add(h, max(abs(length(k.xz) - R) - .022, max(k.y, -k.y - .25 - .19 * pet)) * .55, CLOTH, k);
	float legs = min(min(cap(p, vec3(.08, -.20, 0), vec3(.34, -.44, .18), .062, .050), cap(p, vec3(.34, -.44, .18), vec3(.16, -.72, .02), .050, .034)), min(cap(p, vec3(-.08, -.2, 0), vec3(-.14, -.58, 0), .060, .048), cap(p, vec3(-.14, -.58, 0), vec3(-.22, -.96, -.06), .048, .030))); legs = min(legs, min(cap(p, vec3(.16, -.72, .02), vec3(.10, -.86, .06), .036, .014), cap(p, vec3(-.22, -.96, -.06), vec3(-.22, -1.10, .02), .034, .014))); add(h, legs, HERB, p);
	float arms = min(min(cap(p, vec3(.10, .26, 0), vec3(.34, .36, .06), .046, .036), cap(p, vec3(.34, .36, .06), vec3(.44, .68, .06), .036, .028)), min(cap(p, vec3(-.10, .26, 0), vec3(-.34, .18, .08), .046, .036), cap(p, vec3(-.34, .18, .08), vec3(-.60, .34, .10), .036, .028))); arms = min(arms, min(length(p - vec3(.45, .73, .06)) - .045, length(p - vec3(-.65, .37, .10)) - .045)); add(h, arms, BONE, p);
	vec3 f = p - vec3(.01, .53, .02); float hd = smin(ell(f, vec3(.165, .175, .16)), ell(f - vec3(0, -.10, .03), vec3(.09, .09, .09)), .06); hd = smin(hd, cap(vec3(abs(f.x), f.yz), vec3(.15, .0, -.02), vec3(.27, .09, -.07), .030, .006), .02); add(h, hd, BONE, f); vec3 g = f - vec3(0, .035, -.035); float hair = max(ell(g, vec3(.20, .19, .185)), -(ell(f - vec3(0, -.05, .17), vec3(.145, .145, .14))));
	hair = smin(hair, bez(f, vec3(0, .16, -.05), vec3(-.06, .36, -.1), vec3(.10, .52, -.1), .085, .006, t), .05); hair = smin(hair, bez(f, vec3(.10, .12, -.05), vec3(.20, .30, -.1), vec3(.36, .30, -.1), .06, .005, t), .04); hair = smin(hair, bez(f, vec3(-.10, .12, -.05), vec3(-.26, .24, -.1), vec3(-.30, .42, -.1), .06, .005, t), .04); add(h, hair * .85, SAND, f); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	if (m == ICE) { float v = sst(.10, .03, abs(fract(q.x * 1.6 + .5) - .5)) + sst(.12, .05, abs(fract(q.y * 6. + abs(q.x) * .8) - .5)) + sst(.72, .95, abs(q.x)); a.c = HUE * .25; a.glow = mix(HUE * .42 + .10, HUE * .12, clamp(v, 0., 1.) * .8); a.rough = .25; }
	if (m == CLOTH) { float e = sst(-.20, -.40, q.y); a.c = mix(vec3(.50, .10, .56), vec3(.95, .55, .88), e); a.glow = a.c * .22; a.rough = .7; } if (m == HERB) { a.c = vec3(.18, .42, .06); a.bump = 0.; }
	if (m == BONE) { a.c = vec3(.90, .58, .40); a.bump = 0.; a.glow = vec3(.10, .05, .03); vec2 f = vec2(abs(q.x), q.y); if (q.z > .02 && q.y > -.16 && abs(q.x) < .15 && p.y > .36) { float e = length((f - vec2(.066, -.015)) / vec2(.036, .046)); a.c = mix(a.c, vec3(.02, .07, .02), sst(1.1, .9, e)); a.glow += vec3(1.3) * sst(.016, .008, length(f - vec2(.058, .004))); a.c = mix(a.c, vec3(.6, .06, .10), sst(.010, .004, abs(q.y + .105 - 3. * q.x * q.x)) * step(abs(q.x), .05)); a.c = mix(a.c, vec3(.95, .35, .30), .6 * sst(.04, .01, length(f - vec2(.10, -.07)))); } }
	if (m == SAND) { a.c = vec3(1., .66, .16) * (.7 + .4 * sin(q.y * 50. + q.x * 22.) * .5 + .15); a.glow = vec3(.22, .12, .01); }
}
float ring_(vec2 u, float R, float w) { float r = length(u * vec2(1., 2.7)); return sst(w, w * .25, abs(r - R)); }
void behind(vec2 u, inout vec3 c) { vec3 P = vec3(.95, .45, 1.); float r = length(u), a = atan(u.x, u.y); c += (HUE * .55) * exp(-r * r * 1.6) + P * .30 * sst(.5, .8, fbm(vec3(a * 2. + r * 3., r * 2., 5.))); c += P * .8 * swipe(u, .94, 3.9, 8.6, .10) + (HUE + .1) * .9 * swipe(u, 1.06, .8, 5.4, .10); }
void before(vec2 u, inout vec3 c) { vec2 k = u - vec2(-.02, -.90); c += (HUE * 1.1 + .2) * (ring_(k, .84, .05) + .6 * ring_(k, .62, .03)) * step(k.y, .02 + .0); for (int i = 0; i < 14; i++) { vec2 q = vec2(hash(vec3(float(i), 1., 2.)), hash(vec3(float(i), 4., 7.))) * 2. - 1.; float s = .012 + .022 * hash(vec3(float(i), 9., 1.)); float d = length(u - q * .92); c += mix(HUE, vec3(1., .6, 1.), step(.5, fract(float(i) * .37))) * (sst(s, .0, d) * 1.6 + .25 * exp(-d * d * 260.)); } }
