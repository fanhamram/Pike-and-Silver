// Wind with a grip: everything it takes hold of comes along.
#define VIEW vec3(.10, .12, .0)
#define SHIFT vec2(.0, .0)
float curl(vec3 p, vec3 at, float R, float turn) { vec3 q = p - at; float a = atan(q.y, q.x) * turn, r = length(q.xy), b = mod(a + 3.14159, 6.28318); float d = 1e3; for (int i = 0; i < 2; i++) { float s = b + 6.28318 * float(i); float k = R * (1. - s / 11.); if (s < 9.5) { d = min(d, length(vec2(r - k, q.z)) - .075 * (1. - s / 10.5)); } } return d * .8; }
Hit map(vec3 p) {
	Hit h = none(); float t; float d = bez(p, vec3(-1.5, .62, .0), vec3(-.3, .74, .0), vec3(.56, .58, .0), .020, .085, t); d = min(d, bez(p, vec3(.56, .58, 0), vec3(1.02, .48, 0), vec3(.92, .18, .0), .085, .070, t)); d = smin(d, bez(p, vec3(.92, .18, 0), vec3(.78, -.10, 0), vec3(.54, .12, .05), .070, .015, t), .03);
	d = min(d, bez(p, vec3(-1.5, -.66, .05), vec3(-.3, -.74, .05), vec3(.40, -.52, .05), .018, .080, t)); d = min(d, bez(p, vec3(.40, -.52, .05), vec3(.86, -.36, .05), vec3(.84, -.74, .05), .080, .060, t)); d = smin(d, bez(p, vec3(.84, -.74, .05), vec3(.70, -1.0, .05), vec3(.48, -.80, .08), .060, .012, t), .03);
	add(h, d * .8, MAGIC, p);
	vec3 q = p - vec3(.02, .0, .12); q.xy = rot(.55) * q.xy; float bowl = length(q * vec3(1., 1.02, 1.) - vec3(0, .02, 0)) - .36; add(h, max(max(bowl, -bowl - .04), -q.y - .04) * .9, STEEL, q); float br = length(q.xz); add(h, max(abs(q.y + .06 + .42 * (br - .36)) - .022, max(br - .62, .33 - br)) * .7, STEEL, q); add(h, length(vec2(br - .62, q.y + .06 + .109)) - .030, STEEL, q); vec3 r = fan(q, 12.); add(h, length(r - vec3(0, .0, .365)) - .032, GOLD, r); add(h, max(abs(q.x) - .020, max(bowl - .03, -q.y + .05)) * .8, STEEL, q); return h;    // somebody's helmet
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == MAGIC) { a.c = HUE * .6 + .2; a.glow = HUE * .75 + .06; a.rough = .3; } }
void behind(vec2 u, inout vec3 c) { for (int i = 0; i < 8; i++) { float f = float(i), y = -.9 + .25 * f + .07 * sin(f * 3.); c += (HUE * .9) * (.45 + .6 * hash(vec3(f, 1., 1.))) * streak(u, vec2(-1.2, y * .75), vec2(1.2, y), .05); } c += (HUE * 1.2 + .1) * streak(u, vec2(.05, .0), vec2(1.5, .10), .34) * .7; }
