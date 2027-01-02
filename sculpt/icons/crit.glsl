#define VIEW vec3(-.25, .10, .18)
#define SHIFT vec2(.20, -.20)
#define ZOOM .98
#define HUE vec3(1., .48, .10)
float clover(vec2 p) { p = rot(.785) * p; vec2 q = abs(p); q = q.x > q.y ? q.yx : q; float a = (q.y > 0.) ? heart2(vec2(q.x, q.y - .02) * 2.5) / 2.5 : 1.; return a; }
Hit map(vec3 p) {
	Hit h = none(); float r = length(p); float b = r - .66; vec3 n = p / max(r, .01); vec2 u = p.xy; float front = step(0., p.z);
	float c = mix(1., clover(u), front), stem = mix(1., seg2(u, vec2(.02, -.02), vec2(.13, -.46)) - .022, front); float k = min(c, stem);
	float dent = .010 * (noise(p * 7.) - .5); add(h, b + dent + .022 * sst(.035, .0, k), LEAD, p); add(h, max(b - .042, k) * .8, GOLD, p); add(h, max(abs(b) - .03, abs(length(u) - .54) - .022) * .8 + (1. - front), GOLD, p);
	return h;
}
vec4 haze(vec3 p) {   // the fire it drags behind it
	vec2 d = vec2(-.7071, .7071), k = vec2(.7071, .7071); float l = dot(p.xy, d), x = dot(p.xy, k), s = length(vec2(x, p.z)), w = mix(.80, .30, sst(.1, 1.75, l)), v = fbm(vec3(l * 1.3 - 2., x * 4.2, p.z * 4.2 + 3.)), f = sst(w, w * .35, s + .55 * (v - .5)) * sst(-.5, .2, l) * sst(1.95, .7, l + .9 * (v - .5));
	return vec4(mix(vec3(1., .10, .01), vec3(1., .62, .16), sst(.35, .95, f * (1.1 - .35 * l))), 2.6 * f);
}
