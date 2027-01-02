//use abilities/kratt.glsl
// Somebody else's sword, in his rake of a hand.
#define VIEW vec3(.42, .22, -.10)
#define SHIFT vec2(.04, .10)
#define ZOOM .90
Hit map(vec3 p) {
	Hit h = none(); vec3 r = p - vec3(.10, .30, -.05); r.xy = rot(-.30) * r.xy; rake(h, r);
	vec3 s = p - vec3(-.06, -.52, .10); s.xy = rot(1.12) * s.xy; float w = .120 * (1. - sst(.80, 1.10, s.y)) + .002; add(h, max(edge(s.x, s.z, max(w, .008), .050), max(-s.y - .30, s.y - 1.10)) * .65, STEEL, s); add(h, box(s - vec3(0, -.34, 0), vec3(.30, .050, .065), .035), GOLD, s.yxz); vec3 e = vec3(abs(s.x) - .31, s.y + .33, s.z); add(h, length(e) - .075, GOLD, e); add(h, cyl(s - vec3(0, -.56, 0), .062 + .008 * sin(s.y * 70.), .19, .02) * .8, BLUE, s); add(h, length(s - vec3(0, -.79, 0)) - .095, GOLD, s); add(h, ell(s - vec3(0, -.34, .065), vec3(.06, .06, .04)), BLOOD, s); return h;
}
void before(vec2 u, inout vec3 c) { vec2 k = u - vec2(-.62, -.72); c += (HUE + .5) * .9 * burst(rot(.3) * k, 4., .26, .03); k = u - vec2(.50, -.20); c += (HUE + .5) * .7 * burst(k, 4., .16, .02); }
