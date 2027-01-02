// His coat of mail, and everybody wearing it.
#define VIEW vec3(.14, .10, .0)
#define SHIFT vec2(.0, .10)
#define ZOOM .92
const float SHARED = 30.;
float cuff(vec3 p) { return dot(vec2(abs(p.x), p.y) - vec2(.74, .12), normalize(vec2(.80, -.62))); }      // how far past the end of the sleeve, and how far inside the neck
float neck(vec3 p) { return .24 - length((p - vec3(0, .66, .10)) * vec3(.9, 1., .9)); }
float shirt(vec3 p) {
	vec3 q = vec3(abs(p.x), p.yz); float w = .41 + .16 * sst(-.25, -1., p.y) + .04 * sst(.0, .5, p.y); float d = length(vec2(max(abs(p.x) - w + .26, 0.), p.z * 1.15)) - .26; d = smax(d, max(p.y - .56, -p.y - .96), .06);
	float s = smax(cap(q, vec3(.30, .36, 0), vec3(.80, .02, .02), .215, .225), cuff(p), .03); d = smax(d, -(length(max(vec2(abs(p.x) - .008 - .07 * (-p.y - .66), p.y + .66), 0.)) - .012), .03); return smax(smin(d, s, .10), neck(p), .04);
}
Hit map(vec3 p) {
	Hit h = none(); float d = shirt(p); vec2 k = p.xy * 13.; k.x += .5 * mod(floor(k.y), 2.); vec2 c = fract(k) - .5; float ring = abs(length(c * vec2(1., .9)) - .34); add(h, (d + .018 * sst(.0, .22, ring)) * .6, STEEL, vec3(c, p.z));
	float side = sst(.44, .52, abs(p.x)), hem = min(min(p.y + .87, -neck(p) - .07), mix(9., -cuff(p) - .085, side)); add(h, max(d - .024, hem) * .6, GOLD, p);
	add(h, max(d - .035, abs(p.y + .22) - .055) * .7, LEATHER, p.yxz); add(h, max(max(d - .060, box2(p.xy - vec2(.02, -.22), vec2(.10, .085), .02)), -box2(p.xy - vec2(.02, -.22), vec2(.055, .042), .01)) * .7, GOLD, p);
	for (int i = 0; i < 2; i++) { float s = float(i) * 2. - 1.; vec3 q = (p - vec3(.84 * s, .40, -.62)) * 1.6; add(h, shirt(q) / 1.6 * .7, SHARED, q); q = (p - vec3(.80 * s, -.58, .30)) * 2.5; add(h, shirt(q) / 2.5 * .7, SHARED, q); } return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == STEEL) { float r = abs(length(q.xy * vec2(1., .9)) - .34); a.c = mix(vec3(.05, .055, .08), vec3(.62, .68, .78), sst(.20, .08, r)); a.metal = .8; a.rough = .34; } if (m == SHARED) { vec2 k = q.xy * 9.; k.x += .5 * mod(floor(k.y), 2.); float r = abs(length(fract(k) - .5) - .34); a.c = HUE * .10; a.glow = HUE * (.22 + .55 * sst(.18, .05, r)) + (HUE * 1.3 + .2) * pow(1. - abs(n.z), 1.5); a.rough = .3; } }
void behind(vec2 u, inout vec3 c) { float r = length(u); c += HUE * .55 * exp(-r * r * 2.); }
