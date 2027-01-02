//use boots.glsl
#define VIEW vec3(-.34, .20, .06)
#define SHIFT vec2(.10, .02)
#define ZOOM .96
#define HUE vec3(.42, .90, .34)
Hit map(vec3 p) {
	Hit h = none(); boot(h, p, .58, .30, LEATHER, GOLD); vec3 q = p - vec3(-.245, .64, 0); float cuff = cone(q * vec3(1., 1., 1.08), .18, .30, .47, .02) * .85; cuff = max(cuff, -cone((q - vec3(0, .06, 0)) * vec3(1., 1., 1.08), .21, .24, .44, .02) * .85); add(h, cuff, HERB, p); add(h, tor((q - vec3(0, .175, 0)) * vec3(1., 1., 1.08), .455, .036) * .85, GOLD, p); add(h, tor((q - vec3(0, -.17, 0)) * vec3(1., 1., 1.08), .305, .034) * .85, GOLD, p);
	add(h, max(foot(p, .026), .36 - p.x - .25 * (p.y + .6)) * .85, GOLD, p); add(h, ankle(p, .050, .026), GOLD, p); add(h, ell(p - vec3(.10, -.27, .225), vec3(.075, .075, .05)), BLUE, p);
	vec3 w = p - vec3(-.26, -.30, .26); w.yz = rot(.18) * w.yz; for (int i = 0; i < 5; i++) { float k = float(i); vec3 e = w - vec3(-.02 * k, .055 * k - .02, .012 * k); e.xy = rot(-(3.02 - .21 * k)) * e.xy; e.y += .34 * e.x * (e.x - .25); float l = .25 + .060 * k; add(h, ell(e - vec3(l, 0, 0), vec3(l, .070, .030)) * .8, BONE, e.yxz * 1.6); } add(h, length(w - vec3(.01, .06, .02)) - .085, GOLD, w);      // wings at the heel
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == HERB) { a.c = vec3(.045, .17, .05) * (1. + .8 * (fbm(q * 5.) - .5)); a.rough = .6; } if (m == BLUE) { a.c = vec3(.02, .30, .08); a.glow = vec3(.10, .65, .14); a.rough = .08; } if (m == BONE) { a.c = mix(vec3(.90, .86, .74), vec3(.95, .58, .14), sst(.45, .95, q.y / 1.6)); } }
vec4 haze(vec3 p) { float l = fbm(vec3(p.x * 1.1 - 3., p.y * 7., p.z * 2.)); return vec4(vec3(.45, .9, .30), 1.8 * sst(.54, .76, l) * sst(.3, -.6, p.x) * sst(1.1, .3, abs(p.y)) * step(p.z, -.1)); }
