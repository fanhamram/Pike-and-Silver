//use abilities/greenman.glsl
// Vines round a heart, drinking.
#define VIEW vec3(-.18, .08, .06)
#define SHIFT vec2(.0, -.02)
#define ZOOM .94
float heart(vec3 p) { float d = heart2(vec2(p.x, p.y + .74) / 1.22) * 1.22; return length(vec2(max(d + .34, 0.), p.z * 1.02)) - .34; }
Hit map(vec3 p) {
	Hit h = none(); float d = heart(p); d -= .025 * sst(.5, .7, fbm(p * 3.5 + 2.)); add(h, d * .8, FLESH, p);
	float a = atan(p.x, p.z), v1 = (p.y - .30 * a * .55 - .02); v1 = (fract(v1 / .52 + .5) - .5) * .52; float s = heart(p) - .035; add(h, (length(vec2(v1 * .86, s)) - .070) * .55, VINE, vec3(p.y, a * 2., s)); float v2 = p.y + .24 * a - .22; v2 = (fract(v2 / .80 + .5) - .5) * .80; add(h, (length(vec2(v2 * .9, s - .03)) - .048) * .5, VINE, vec3(p.y, a * 2., s));
	float t; add(h, bez(p, vec3(-.52, -.10, .25), vec3(-1.10, -.50, .3), vec3(-1.35, -1.20, .1), .085, .120, t), VINE, vec3(p.x, t * 5., p.z)); add(h, bez(p, vec3(-.10, -.55, .25), vec3(-.45, -1.0, .35), vec3(-1.20, -1.05, .2), .065, .100, t), VINE, vec3(p.x, t * 5., p.z)); add(h, bez(p, vec3(.42, .55, .15), vec3(.85, 1.05, .2), vec3(1.0, .60, .2), .055, .012, t), VINE, vec3(p.x, t * 5., p.z));
	for (int i = 0; i < 3; i++) { float f = float(i); vec3 k = p - (i == 0 ? vec3(.52, .62, .32) : i == 1 ? vec3(-.66, .20, .36) : vec3(.34, -.46, .36)); k.xy = rot(i == 0 ? .9 : i == 1 ? -1.2 : 2.2) * k.xy; k.yz = rot(-.3) * k.yz; add(h, autumn(k / .44, .25) * .44 * .8, LEAF + fract(f * .41 + .1), k / .44); } return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { wood(m, q, p, a); if (m == FLESH) { a.c *= 1.05; a.rough = .2; a.glow = vec3(.10, .0, .0); } if (m == VINE) { float k = sst(.35, .5, sin(q.y * 7. + 1.)) * sst(.56, .70, fbm(p * 4. + 1.) + .12); a.glow = vec3(1.1, .10, .04) * k * .8; } }
void before(vec2 u, inout vec3 c) { for (int i = 0; i < 8; i++) { float f = float(i), t = f / 8.; vec2 o = mix(vec2(-.35, -.2), vec2(-1.1, -.85), t) + .12 * vec2(sin(f * 2.), cos(f * 3.)); float r = .030 + .018 * sin(f * 5.); c += (HUE * 1.3 + .2) * sst(r, r * .2, length(u - o)) + HUE * .45 * exp(-dot(u - o, u - o) * 130.); } }
