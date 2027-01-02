//use skull.glsl
// A skull, and the ball that has just gone through the middle of its forehead.
#define VIEW vec3(-.34, .06, -.10)
#define ZOOM 1.16
#define SHIFT vec2(-.04, -.06)
const vec3 HOLE = vec3(.02, .36, .44);
Hit map(vec3 p) {
	Hit h = none(); float d = skull(p); vec3 q = p - HOLE; float a = atan(q.x, q.y), r = length(q.xy);
	float crack = abs(sin(a * 2.5 + .5 + 1.3 * sin(r * 9.))) * r; float c = max(crack - .020 * sst(.48, .10, r), r - .46); d = max(d, -max(c, abs(q.z) - .5) * .7) ; d = smax(d, -(r - .105 - .012 * sin(a * 7.)), .03);
	add(h, d * .8, BONE, p); add(h, skull(p * 1.07) + .035, BLOOD, p);
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { float r = length((p - HOLE).xy); a.c *= mix(1., .45, sst(.24, .10, r) * step(0., p.z)); if (m == BLOOD) { a.c = vec3(.05, .01, .01); a.glow = vec3(.0); } float eye = length(vec3(abs(p.x), p.yz) - vec3(.185, .01, .30)); a.c *= mix(1., .25, sst(.17, .10, eye)); }
const vec2 AT = vec2(-.135, .335);
void behind(vec2 u, inout vec3 c) {   // out at the back again, with splinters of bone
	c += (HUE * 1.5 + .1) * streak(u, vec2(.35, .16), vec2(1.5, -.24), .30) + vec3(1.2) * streak(u, vec2(.35, .16), vec2(1.3, -.17), .10);
	for (int i = 0; i < 9; i++) { float f = float(i); vec2 o = vec2(.60 + .55 * hash(vec3(f, 1., 2.)), .12 - .22 * f / 9. + .62 * (hash(vec3(f, 5., 1.)) - .5)); vec2 k = rot(f * 2.1) * (u - o); float r = .028 + .040 * hash(vec3(f, 7., 7.)); c = mix(c, vec3(.75, .66, .48) * (.7 + .5 * hash(vec3(f, 2., 9.))), sst(.012, -.006, tri2(k, vec2(-r, -r), vec2(r * 1.3, -r * .4), vec2(-.2 * r, r * 1.5)))); }
}
void before(vec2 u, inout vec3 c) { vec2 k = u - AT; c += (HUE * 1.7 + .3) * streak(u, AT, vec2(-1.35, .86), .15) + vec3(.9) * streak(u, AT, vec2(-1.0, .71), .05) + (HUE + .2) * .7 * burst(rot(.2) * k, 9., .34, .05) * sst(.05, .12, length(k)) + HUE * .35 * exp(-dot(k, k) * 26.); }
