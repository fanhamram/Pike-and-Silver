#define VIEW vec3(.52, .20, -.16)
#define HUE vec3(.72, .16, .60)
#define ZOOM 1.02
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p; float cover = box(vec3(q.x, q.y, abs(q.z) - .20), vec3(.64, .84, .045), .025); add(h, cover, HIDE, q);
	float back = max(length(vec2(max(-(q.x + .60), 0.) * 1.5, q.z)) - .245, max(abs(q.y) - .84, q.x + .58)); add(h, back * .8, HIDE, q); for (int i = 0; i < 4; i++) { float y = -.54 + .36 * float(i); add(h, max(max(length(vec2(max(-(q.x + .60), 0.) * 1.5, q.z)) - .275, abs(q.y - y) - .035), q.x + .55) * .8, GOLD, q); }   // the bands on its back
	add(h, box(q - vec3(.02, 0, 0), vec3(.58, .79, .17), .01), PAPER, q);
	vec3 c = vec3(abs(q.x - .02) - .62, abs(q.y) - .84, q.z - .235); float cor = max(ext(-(c.x + c.y + .24) * .7071, c.z + .03, .055, .01), max(c.x - .02, c.y - .02)); if (q.z > 0. && q.x > -.60) { add(h, cor * .8, GOLD, c); }
	vec3 e = q - vec3(.02, .04, .25); float lid = length(vec2(abs(e.x), 0.) * .0 + e.xy * vec2(1., 1.)) ; float al = max(length(e.xy - vec2(0, -.20)) - .40, length(e.xy - vec2(0, .20)) - .40); add(h, max(ext(al, e.z, .075, .03), -(al + .060)) * .8, FLESH, e); add(h, max(ell(e, vec3(.27, .22, .17)), al + .02) * .9, BONE, e);    // an eye set in the cover, and it looks
	vec3 f = fanz(e, 14.); float th = mix(.34, .225, sst(.2, 1., abs(normalize(e.xy + .001).y))); add(h, cap(f, vec3(0, th + .01, .02), vec3(0, th + .12, .05), .034, .004) * .8, BONE, f);                     // with teeth round it
	vec3 s = q - vec3(.02, -.60, 0); add(h, max(box(s, vec3(.67, .055, .265), .02), -box(s, vec3(.60, .2, .235), .02)), LEATHER, s.yxz); add(h, box(s - vec3(.50, 0, .275), vec3(.085, .085, .025), .02), GOLD, s);
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	vec2 e = p.xy - vec2(.02, .04); if (m == BONE && length(e) < .24) { float r = length(e - vec2(.03, -.01)); a.rough = .06; a.c = mix(vec3(.80, .74, .60), vec3(.50, .05, .05), .6 * sst(.12, .24, r)); a.c = mix(a.c, vec3(.70, .02, .06), sst(.125, .115, r)); a.glow = vec3(1., .05, .12) * sst(.125, .06, r) * .55; float sl = length((e - vec2(.03, -.01)) * vec2(3.4, .95)); a.c = mix(a.c, vec3(.01), sst(.11, .09, sl)); a.glow *= sst(.09, .11, sl); }
	if (m == PAPER) { a.c *= .72 + .36 * step(.5, fract(q.z * 46.)) ; }
	if (m == HIDE) { a.c = vec3(.17, .035, .12) * (1. + 1.1 * (fbm(q * 5.) - .5)); float b = box2(q.xy - vec2(.02, 0.), vec2(.50, .70), .05); a.c = mix(a.c, vec3(.62, .36, .08), sst(.012, .004, abs(b)) * step(.5, n.z)); }
}
