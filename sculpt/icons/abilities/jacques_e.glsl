//use boots.glsl
// Shot through the boot: whoever this hits limps away and leaves a trail.
#define VIEW vec3(-.30, .16, .16)
#define SHIFT vec2(.06, .02)
#define ZOOM 1.02
const vec3 HOLE = vec3(-.02, -.28, .22);
Hit map(vec3 p) { Hit h = none(); p.y -= .08; boot(h, p, .62, .36, LEATHER, HIDE); float r = length((p - HOLE).xy); if (h.m == LEATHER) { h.d = smax(h.d, -max(r - .085 - .015 * sin(atan(p.x - HOLE.x, p.y - HOLE.y) * 6.), -p.z), .03); } add(h, max(band(p, .48, .62, .36, .15, .045), -mouth(p, .62, .36)), LEATHER, p.yxz); return h; }
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	p.y -= .08; vec2 k = (p - HOLE).xy; float r = length(k), v = fbm(vec3(p.xy * 5., 2.)), run = sst(.14, .02, abs(k.x + .04 * sin(k.y * 9.)) + .2 * (v - .5)) * step(k.y, 0.) * step(0., p.z); float wet = clamp(sst(.34, .20, r + .30 * (v - .5)) * step(0., p.z) + run, 0., 1.);
	a.c = mix(a.c, vec3(.30, .012, .015), wet); a.rough = mix(a.rough, .12, wet); a.glow += vec3(.16, .0, .0) * wet; a.c *= mix(1., .1, sst(.10, .07, r) * step(0., p.z));
}
const vec2 AT = vec2(-.02, -.20);
void behind(vec2 u, inout vec3 c) { c += HUE * 1.5 * streak(u, AT, vec2(-1.3, .42), .15); }
void before(vec2 u, inout vec3 c) {
	vec2 k = u - AT; c += (HUE * 1.3 + .35) * streak(u, AT, vec2(-1.3, .42), .10);
	float a = atan(k.x, k.y), r = length(k), v = noise(vec3(a * 3.2, 1., 4.)), v2 = noise(vec3(a * 9., 5., 4.)); float s = sst(.03, -.03, r - .20 - .46 * v * v2 * sst(-.9, .8, k.x / max(r, .01)) * 1.9); vec3 red = mix(vec3(.16, .0, .005), vec3(.34, .014, .018), noise(vec3(u * 9., 2.)));
	c = mix(c, red, s * .92 * sst(.05, .11, r)); for (int i = 0; i < 9; i++) { float f = float(i); vec2 o = vec2(.34 + .55 * hash(vec3(f, 1., 2.)), .62 * (hash(vec3(f, 5., 1.)) - .5)); float d = length((k - o) * vec2(.7, 1.)) - .022 - .035 * hash(vec3(f, 7., 7.)); c = mix(c, vec3(.30, .012, .016), sst(.012, -.012, d)); }
	c += vec3(1.8, 1.7, 1.6) * burst(k, 8., .20, .05);
}
