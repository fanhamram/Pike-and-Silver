//use abilities/griet.glsl
// Lead flattens on a good breastplate. Iron does not.
#define VIEW vec3(-.52, .16, .0)
#define SHIFT vec2(-.02, .02)
#define ZOOM .98
Hit map(vec3 p) {
	Hit h = none(); float bow = p.z + .30 * (p.x * p.x + p.y * p.y * .55) + .10; float d2 = box2(p.xy, vec2(.92, .96), .22); d2 = smax(d2, -(length(p.xy - vec2(0, 1.16)) - .42), .05);
	float a = atan(p.x, p.y), rag = .42 + .07 * sin(a * 5. + .6) + .04 * sin(a * 11.); float hole = length(p.xy) - rag; add(h, max(ext(d2, bow, .050, .02), -hole) * .7, STEEL, p);
	float e = abs(d2 + .07) - .030; add(h, max(ext(e, bow - .05, .035, .015), -hole) * .7, GOLD, p);
	vec3 q = fanz(vec3(rot(.31) * p.xy, p.z), 7.); vec3 k = q - vec3(0, .47, .02); k.yz = rot(.95) * k.yz; add(h, ext(tri2(k.xy, vec2(-.19, .0), vec2(.19, .0), vec2(0, -.40)), k.z, .028, .01) * .8, STEEL, k);
	add(h, length(p - vec3(0, 0, .58)) - .36, SHOT, p); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { forge(m, q, a); float r = length(p.xy); if (m == STEEL) { a.c *= .85; a.glow = vec3(1.2, .50, .08) * sst(.62, .36, r) * .8; } }
void behind(vec2 u, inout vec3 c) { c += vec3(1., .5, .1) * .4 * exp(-dot(u, u) * 3.); }
void before(vec2 u, inout vec3 c) { vec2 o = vec2(.28, .0); for (int i = 0; i < 9; i++) { float f = float(i), a = 6.28 * (f + .5 * hash(vec3(f, 4., 2.))) / 9., R = .62 + .36 * hash(vec3(f, 2., 9.)); vec2 w = vec2(sin(a), cos(a)); c += vec3(1.6, 1.05, .4) * streak(u, o + w * R, o + w * (R - .30), .032); } }
