#define VIEW vec3(.20, .30, .12)
#define SHIFT vec2(.0, -.10)
#define ZOOM 1.02
Hit map(vec3 p) {
	Hit h = none(); float d = smin(ell(p - vec3(-.17, .05, 0), vec3(.52, .56, .44)), ell(p - vec3(.24, .03, .02), vec3(.44, .52, .42)), .18); d = smin(d, ell(p - vec3(.10, -.34, .02), vec3(.38, .50, .34)), .28); d += .014 * sin(p.y * 13. + p.x * 9. + 3. * noise(p * 4.)) * sst(.0, -.4, p.y);
	float t, v = 1e3; v = min(v, bez(p, vec3(.06, .10, .40), vec3(-.12, -.20, .52), vec3(.02, -.60, .36), .045, .018, t)); v = min(v, bez(p, vec3(-.02, -.12, .45), vec3(-.30, -.18, .46), vec3(-.42, -.40, .22), .030, .012, t)); v = min(v, bez(p, vec3(-.03, -.25, .44), vec3(.20, -.32, .46), vec3(.34, -.52, .24), .030, .012, t)); v = min(v, bez(p, vec3(.06, .08, .41), vec3(.34, .00, .46), vec3(.56, -.16, .22), .030, .012, t));
	add(h, smin(d, v, .05) * .85, FLESH, p);
	// the great vessels, cut short
	float o = bez(p, vec3(-.05, .35, .05), vec3(-.02, 1.08, .05), vec3(.46, .82, -.02), .165, .135, t); float in_ = bez(p, vec3(-.05, .35, .05), vec3(-.02, 1.08, .05), vec3(.56, .76, -.02), .105, .085, t); add(h, smax(max(o, dot(p - vec3(.50, .80, 0), normalize(vec3(.75, -.5, 0)))), -in_, .02) * .8, BLOOD, p);
	o = cap(p, vec3(-.36, .30, .05), vec3(-.50, .84, .05), .135, .120); in_ = cap(p, vec3(-.36, .30, .05), vec3(-.54, 1.0, .05), .080, .075); add(h, smax(max(o, dot(p - vec3(-.50, .80, 0), normalize(vec3(-.2, 1., .15)))), -in_, .02), BLUE, p);
	o = cap(p, vec3(.02, .75, .05), vec3(.0, 1.04, .05), .085, .078); in_ = cap(p, vec3(.02, .75, .05), vec3(.0, 1.2, .05), .045, .045); add(h, smax(max(o, p.y - 1.02), -in_, .02), BLOOD, p);
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	if (m == FLESH) { float t, v = bez(p, vec3(.06, .10, .40), vec3(-.12, -.20, .52), vec3(.02, -.60, .36), .045, .018, t); v = min(v, bez(p, vec3(-.02, -.12, .45), vec3(-.30, -.18, .46), vec3(-.42, -.40, .22), .030, .012, t)); v = min(v, bez(p, vec3(-.03, -.25, .44), vec3(.20, -.32, .46), vec3(.34, -.52, .24), .030, .012, t)); v = min(v, bez(p, vec3(.06, .08, .41), vec3(.34, .00, .46), vec3(.56, -.16, .22), .030, .012, t)); a.c = mix(a.c, vec3(.12, .03, .16), sst(.02, -.004, v)); float fat = sst(.55, .70, fbm(p * 3.2 + 2.)) * sst(-.1, .3, p.y); a.c = mix(a.c, vec3(.80, .52, .26), fat * .75); a.c *= mix(.42, .80, sst(-.7, .4, p.y)); a.rough = .16; a.bump = .004; }
	if (m == BLUE) { a.c = vec3(.20, .12, .32); a.rough = .2; } if (m == BLOOD) { a.c = vec3(.50, .05, .06); a.glow = vec3(0.); }
}
