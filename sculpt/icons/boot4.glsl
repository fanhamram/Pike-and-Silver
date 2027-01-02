//use boots.glsl
#define VIEW vec3(-.38, .22, .08)
#define SHIFT vec2(-.05, .05)
#define ZOOM 1.02
Hit map(vec3 p) {
	Hit h = none(); float top = .44; float t, u = upper(p, top, .30); u = smin(u, bez(p, vec3(.48, -.62, 0), vec3(1.02, -.70, 0), vec3(.98, -.32, 0), .165, .060, t), .10); u = smin(u, bez(p, vec3(.98, -.32, 0), vec3(.95, -.16, 0), vec3(.80, -.24, 0), .060, .030, t), .03); u = max(u, -mouth(p, top, .30)); add(h, u, CLOTH, p); add(h, sole(p), HIDE, p.yxz); add(h, length(p - vec3(.79, -.25, 0)) - .070, GOLD, p);      // a curled toe, with a bell on it
	vec3 q = p - vec3(-.235, .44, 0); float a = atan(q.x, q.z), zig = .10 + .14 * abs(fract(a / (2. * PI) * 9.) - .5) * 2.; float c = leg(p, top + .1, .235, .33); add(h, max(max(c - .030, -c - .02), max(-(p.y - top + .24 - zig), p.y - top - .06)) * .7, GOLD, p); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	if (m == CLOTH) { a.c = vec3(.155, .050, .36) * (1. + .9 * (fbm(q * 4.) - .5)); a.rough = .7; float d = 1e3; d = min(d, star2(p.xy - vec2(-.20, .02), .115, .045, 4.)); d = min(d, star2(p.xy - vec2(-.05, -.36), .085, .033, 4.)); d = min(d, star2(p.xy - vec2(.32, -.55), .100, .040, 4.)); d = min(d, star2(p.xy - vec2(-.34, -.42), .065, .026, 4.)); d = min(d, star2(p.xy - vec2(.62, -.60), .055, .022, 4.)); d += step(n.z, 0.);
		a.c = mix(a.c, vec3(1., .62, .16), sst(.008, .0, d)); a.glow = vec3(1., .58, .20) * (sst(.008, .0, d) * .55 + .12 * exp(-max(d, 0.) * 24.)); }
}
vec4 haze(vec3 p) { vec3 k = p * 6.5; vec3 i = floor(k); vec3 f = fract(k) - .5; return vec4(HUE * .7 + .3, 24. * step(.965, hash(i + 4.)) * exp(-dot(f, f) * 70.) * sst(1.2, .5, length(p))); }
