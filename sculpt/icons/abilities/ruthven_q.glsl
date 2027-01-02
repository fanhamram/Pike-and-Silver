//use abilities/ruthven.glsl
// The point, already there.
#define VIEW vec3(.30, .18, .86)
#define ZOOM .92
Hit map(vec3 p) { Hit h = none(); rapier(h, p - vec3(0, -.62, 0), 1.86); return h; }
void behind(vec2 u, inout vec3 c) {
	vec2 a = vec2(.98, .84), b = vec2(-1.3, -1.15); c += (HUE * .55 + vec3(.10, .12, .35)) * streak(u, a, b, .42); c += HUE * .9 * streak(u, a, b, .15);
	for (int i = 0; i < 5; i++) { float f = float(i) - 2., k = hash(vec3(f, 2., 5.)); vec2 o = vec2(-.72, .84) * f * .26; c += HUE * .8 * streak(u, mix(a, b, .28 + .3 * k) + o, mix(a, b, .9) + o, .035); }
}
void before(vec2 u, inout vec3 c) { vec2 k = u - vec2(.94, .82); c += vec3(1.5) * burst(rot(.3) * k, 8., .36, .035) + HUE * .5 * exp(-dot(k, k) * 20.); }
