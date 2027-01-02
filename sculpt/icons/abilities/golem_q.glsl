//use abilities/golem.glsl
// Out of the sky, fists first.
#define VIEW vec3(.42, -.04, .10)
#define SHIFT vec2(.05, .16)
#define ZOOM .84
Hit map(vec3 p) {
	Hit h = none(); vec3 q = vec3(abs(p.x), p.yz); float s = p.x < 0. ? 0. : 5.;
	float d = ell(p - vec3(0, .18, .0), vec3(.52, .40, .34)); d = smin(d, ell(p - vec3(0, -.10, -.12), vec3(.33, .30, .26)), .10); d = smin(d, ell(q - vec3(.44, .26, .06), vec3(.27, .25, .25)), .06); add(h, d * .75, CLAY, p * 1.3);
	vec3 k = p - vec3(0, .50, .44); k.yz = rot(-.20) * k.yz; vec3 e = vec3(abs(k.x), k.yz); d = smin(ell(k - vec3(0, .06, -.04), vec3(.225, .255, .24)), box(e - vec3(0, -.13, .03), vec3(.165, .15, .16), .08), .08); d = smin(d, box(k - vec3(0, .02, .20), vec3(.19, .032, .05), .03), .03); d = smin(d, cap(k, vec3(0, .0, .22), vec3(0, -.10, .27), .036, .050), .03); d = smax(d, -ell(e - vec3(.088, -.035, .235), vec3(.058, .034, .06)), .02); add(h, d * .8, CLAY, k * 1.3 + 8.); add(h, ell(e - vec3(.088, -.035, .195), vec3(.048, .028, .03)), GEM, p);
	d = smin(cap(q, vec3(.56, .20, .12), vec3(.72, -.20, .34), .185, .175), cap(q, vec3(.72, -.20, .34), vec3(.50, -.56, .50), .185, .22), .05); d = smin(d, box(q - vec3(.42, -.74, .54), vec3(.235, .21, .21), .11), .06); add(h, d * .75, CLAY, q * 1.3 + s);
	for (int i = 0; i < 3; i++) { add(h, ell(q - vec3(.27 + .15 * float(i), -.91, .58), vec3(.085, .070, .13)), COBBLE, q * 2. + float(i)); }
	d = smin(cap(q, vec3(.20, -.22, -.14), vec3(.36, -.10, -.52), .165, .150), cap(q, vec3(.36, -.10, -.52), vec3(.34, .22, -.86), .145, .160), .05); d = smin(d, box(q - vec3(.34, .34, -.94), vec3(.15, .17, .12), .07), .05); add(h, d * .75, CLAY, q * 1.3 + s + 3.);
	for (int i = 0; i < 9; i++) { float f = float(i), r = floor(f / 3.), c = mod(f, 3.) - 1. + .5 * mod(r, 2.) - .25; vec3 k = p - vec3(.30 * c, .50 - .17 * r, -.20 - .07 * r + .08 * r * r * .3); k.yz = rot(-.75 + .25 * r) * k.yz; k.z = -k.z; add(h, tile(k, .145) * .7, TILE, vec3(f, 3., c)); } return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { clay(m, q, p, a); if (m == GEM) { a.glow = vec3(2.4, 1.5, .5); } }
void behind(vec2 u, inout vec3 c) {
	for (int i = 0; i < 6; i++) { float f = float(i), x = -.62 + .26 * f; c += (HUE * .9 + .08) * streak(u, vec2(x - .06, .05 + .25 * sin(f * 2.3)), vec2(x - .42, 1.6), .075); }
	float g = u.y + .80 - .05 * (fbm(vec3(u * 5., 1.)) - .5); vec2 o = vec2(u.x - .10, (u.y + .92) * 3.2); vec3 e = mix(vec3(.05, .03, .025), vec3(.16, .10, .06), fbm(vec3(u * 7., 2.))); float k = cracks(o * 1.3) - .05 * sst(1.9, .2, length(o)); e = mix(e, flame(.75), sst(.02, -.01, k)); e += HUE * .6 * exp(-dot(o, o) * 1.6); c = mix(c, e, sst(.01, -.02, g));
}
void before(vec2 u, inout vec3 c) { vec2 k = (u - vec2(.10, -.82)) * vec2(1., 3.4); c += (HUE * 1.2 + .15) * sst(.09, .0, abs(length(k) - .92)) * .9; clods(u, vec2(.08, -.86), 20., c); }
