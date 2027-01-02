// His mushrooms: a pink cap with pale warts, lit from inside. (0,0) is where the stalk meets the cap, and r is how wide the cap is.
const float CAP = 30., WART = 31., GILL = 32., STALK = 33.;
void mushroom(inout Hit h, vec3 p, float r, float stalk, float bend) {
	vec3 q = p / r; float d = ell(q - vec3(0, .02, 0), vec3(1., .78, 1.)); d = smax(d, -(length(q - vec3(0, -.62, 0)) - .78), .10); add(h, d * r * .8, CAP, q);
	vec3 w = q; float a = atan(w.x, w.z), y = acos(clamp(w.y / length(w * vec3(.78, 1., .78)), -1., 1.)); float row = clamp(floor(y / .40 + .5), 0., 3.), n = max(row * 5., 1.), an = (floor(a / (2. * PI) * n + .5 * fract(row * .5) * 2. + .5) - .5 * fract(row * .5) * 2.) * 2. * PI / n, ya = row * .40; vec3 at = vec3(sin(ya) * sin(an), .78 * cos(ya), sin(ya) * cos(an)); add(h, ell(w - at - vec3(0, .02, 0), vec3(.115, .10, .115) * (1. - .12 * row)) * r * .6, WART, q);
	float g = ell(q - vec3(0, .0, 0), vec3(.90, .30, .90)); add(h, max(g, q.y) * r * .7, GILL, q);
	float k = clamp(-p.y / stalk, 0., 1.); vec3 s = p; s.x -= bend * k * k; add(h, max(length(s.xz) - r * (.20 + .14 * k * k), max(p.y, -p.y - stalk)) * .7, STALK, p); add(h, ell(s - vec3(0, -stalk * .35, 0), vec3(r * .36, r * .10, r * .36)) * .8, STALK, p);
}
void mushy(float m, vec3 q, vec3 p, inout Mat a) {
	if (m == CAP) { float v = fbm(q * 3.); a.c = mix(vec3(.62, .07, .30), vec3(.86, .22, .50), v) * mix(1.2, .7, sst(.5, -.1, q.y)); a.rough = .22; a.glow = vec3(.20, .01, .09) * sst(.6, .0, q.y); a.bump = 0.; a.metal = 0.; }
	if (m == WART) { a.c = vec3(.92, .84, .80); a.rough = .7; a.glow = vec3(.10, .06, .08); }
	if (m == GILL) { float f = abs(fract(atan(q.x, q.z) * 7.) - .5) * 2.; a.c = vec3(.80, .62, .60) * mix(.5, 1., f); a.glow = HUE * (.25 + .7 * f); a.rough = .8; }
	if (m == STALK) { a.c = vec3(.80, .74, .60) * (.75 + .5 * fbm(p * vec3(14., 2., 14.))); a.rough = .7; a.glow = HUE * .12; }
}
