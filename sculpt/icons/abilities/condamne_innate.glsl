// A good sword, gone soft.
#define VIEW vec3(.12, .30, .0)
#define SHIFT vec2(.02, .10)
#define ZOOM 1.02
const vec3 A0 = vec3(-.30, .40, 0), A1 = vec3(.66, .52, 0), A2 = vec3(.60, -.78, .0);
Hit map(vec3 p) {
	Hit h = none(); float t; float d = bez(p, A0, A1, A2, .0, .0, t); float w = .170 * (1. - .75 * sst(.80, 1., t)) * (1. + .22 * sst(.55, .9, t)) + .018 * sin(t * 16.) * sst(.45, .8, t); vec2 e = vec2(length(p.xy - mix(mix(A0, A1, t), mix(A1, A2, t), t).xy), p.z); add(h, (length(vec2(max(e.x - w + .04, 0.), max(abs(p.z) - .035 * (1. - .7 * e.x / w), 0.))) - .035) * .6, STEEL, vec3(p.y, t * 2., p.z));
	vec3 g = p - A0; g.xy = rot(-.10) * g.xy; add(h, box(g, vec3(.060, .34, .075), .04), GOLD, g); vec3 k = vec3(g.x, abs(g.y) - .35, g.z); add(h, length(k) - .085, GOLD, g); add(h, cyl((g - vec3(-.26, 0, 0)).yxz, .080 + .009 * sin(g.x * 62.), .22, .02) * .8, HIDE, g.yxz); add(h, length(g - vec3(-.53, 0, 0)) - .125, GOLD, g);
	float q = smin(length((p - vec3(.60, -.90, 0)) * vec3(1., .75, 1.)) - .10, cap(p, vec3(.60, -.6, 0), vec3(.60, -.85, 0), .09, .04), .08); add(h, q * .8, MAGIC, p); q = smin(length((p - vec3(.36, -.40, .0)) * vec3(1., .75, 1.)) - .075, cap(p, vec3(.38, .05, 0), vec3(.36, -.36, 0), .045, .022), .06); add(h, q * .8, MAGIC, p); add(h, length((p - vec3(.34, -.80, .0)) * vec3(1., .8, 1.)) - .055, MAGIC, p); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	float t = q.y * .5; if (m == STEEL) { float k = sst(.25, .85, t + .12 * (fbm(p * 4.) - .5)); a.c = mix(a.c, vec3(.25, .03, .01), k); a.metal *= 1. - .6 * k; a.glow = mix(vec3(0), mix(vec3(.9, .10, .01), vec3(2.0, .95, .20), sst(.55, 1., t)), k); }
	if (m == MAGIC) { a.c = vec3(.3, .1, .02); a.glow = mix(vec3(1.3, .28, .02), vec3(2., 1., .25), sst(-.3, .8, n.z)); }
}
vec4 haze(vec3 p) { float r = length((p.xy - vec2(.52, -.1)) * vec2(1.3, .8)); return vec4(1., .22, .03, 1.1 * exp(-r * r * 6.)); }
