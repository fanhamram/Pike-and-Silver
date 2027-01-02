//use abilities/ruthven.glsl
// What he would rather not show when he smiles.
#define VIEW vec3(.10, -.14, .0)
#define ZOOM .96
#define SHIFT vec2(.0, .06)
float tooth(vec3 p, vec2 o, float w, float l, float tip) { vec3 q = p - vec3(o.x, o.y, .32 - .42 * o.x * o.x); float t = clamp(-q.y / l, 0., 1.), k = w * mix(1., tip, t * t * (1.6 - .6 * t)); return max(length(vec2(q.x, q.z * 1.15 - .10 * t * t)) - k, max(-q.y - l, q.y - .16)) * .62; }
Hit map(vec3 p) {
	Hit h = none(); vec3 m = vec3(abs(p.x), p.yz); float y = p.y - .44 - .30 * p.x * p.x; float gum = length(vec2(y * .85, p.z - .20 + .42 * p.x * p.x)) - .30 + .03 * cos(p.x * 24.); gum = smax(gum, abs(p.x) - 1.02, .2); add(h, gum * .7, FLESH, p);
	add(h, tooth(m, vec2(.135, .30), .135, .34, .72), BONE, m); add(h, tooth(m, vec2(.375, .32), .115, .30, .68), BONE, m); add(h, tooth(m, vec2(.640, .40), .155, 1.06, .02), BONE, m); add(h, tooth(m, vec2(.890, .54), .110, .32, .6), BONE, m);
	vec3 d = p - vec3(.64, -.86, .16); add(h, smin(length(d) - .105, cap(d, vec3(0), vec3(0, .24, 0), .075, .004), .05), BLOOD, d); d = p - vec3(-.64, -.66, .17); add(h, smin(length(d) - .060, cap(d, vec3(0), vec3(0, .16, 0), .045, .004), .04), BLOOD, d); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == BONE) { a.c = vec3(.93, .90, .82); a.rough = .22; a.bump = .001; float b = sst(-.20, -.46, p.y + .16 * sin(p.x * 21.) * .5 + .10 * fbm(p * 9.)) * sst(.48, .56, abs(p.x)); a.c = mix(a.c, vec3(.50, .01, .03), b); a.rough = mix(a.rough, .10, b); } if (m == FLESH) { a.c = vec3(.30, .045, .085) * (1. + .5 * (fbm(q * 3.) - .5)); a.rough = .34; } }
