//use abilities/golem.glsl
// A piece of the river bed on its way to somebody.
#define VIEW vec3(.30, .18, .30)
#define SHIFT vec2(.20, -.14)
#define ZOOM .98
float stone(vec3 p) { float d = length(p * vec3(1., 1.06, .96)) - .70; for (int i = 0; i < 11; i++) { float f = float(i); vec3 n = normalize(vec3(hash(vec3(f, 1., 5.)), hash(vec3(f, 2., 5.)), hash(vec3(f, 3., 5.))) - .5); d = smax(d, dot(p, n) - .54 - .12 * hash(vec3(f, 4., 5.)), .05); } return d + .04 * (fbm(p * 3.) - .5); }
Hit map(vec3 p) {
	Hit h = none(); float d = stone(p); vec3 q = p; float t = abs(dot(p, normalize(vec3(.35, 1., .30))) - .10 - .10 * sin(p.x * 5.) - .05 * sin(p.z * 9.)); add(h, (d + .05 * sst(.07, .0, t)) * .7, RIVER, p); add(h, d + .030, MAGIC, p);
	float e = max(d - .055 - .05 * (split(p * 4.).x - .4), dot(p, normalize(vec3(.5, .75, -.2))) + .26 + .16 * (fbm(p * 5.) - .5)); add(h, e * .6, EARTH, p * 1.5); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { clay(m, q, p, a); if (m == RIVER) { float t = abs(dot(p, normalize(vec3(.35, 1., .30))) - .10 - .10 * sin(p.x * 5.) - .05 * sin(p.z * 9.)); a.glow = flame(sst(.06, .0, t)) * sst(.055, .025, t); } }
void behind(vec2 u, inout vec3 c) { for (int i = 0; i < 7; i++) { float f = float(i) - 3.; vec2 o = vec2(.16, -.10) + vec2(.5, .87) * f * .18, l = vec2(-1.55, 1.05) * (1. - .09 * abs(f)); c += (HUE * 1.0 + .10) * streak(u, o, o + l, .11) * .9; } }
void before(vec2 u, inout vec3 c) { for (int i = 0; i < 9; i++) { float f = float(i); vec2 o = vec2(-.35, .30) + vec2(-.60, .42) * hash(vec3(f, 1., 2.)) + vec2(.5, .87) * (hash(vec3(f, 2., 2.)) - .5) * 1.0; float q = .030 + .05 * hash(vec3(f, 3., 2.)), t = tri2(rot(f * 2.1) * (u - o), vec2(-q, -q), vec2(q * 1.2, -q * .6), vec2(0, q * 1.3)); c = mix(c, vec3(.02), sst(.022, .004, t) * .8); c = mix(c, vec3(.28, .20, .14) * (.7 + hash(vec3(f, 3., 8.))), sst(.006, -.008, t)); } }
