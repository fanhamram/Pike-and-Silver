#define VIEW vec3(.25, .06, -.62)
#define SHIFT vec2(.06, -.03)
#define ZOOM .92
Hit map(vec3 p) {
	Hit h = none(); float tw = .022 * sin(atan(p.x, p.z) * 3. + p.y * 9.); vec3 q = p; q.x += .04 * sin(p.y * 3.); add(h, max(length(q.xz) - .088 - tw - .018 * sst(-.1, .3, p.y), max(p.y - .32, -p.y - 1.5)) * .7, WOOD, q);
	float t; vec3 o = p - vec3(0, .66, 0); for (int i = 0; i < 3; i++) { vec3 k = o; k.xz = rot(float(i) * 2.094 + .5) * k.xz; add(h, bez(k, vec3(0, -.42, .02), vec3(0, -.34, .56), vec3(0, .14, .37), .088, .060, t) * .85, WOOD, k.xzy); add(h, bez(k, vec3(0, .14, .37), vec3(0, .36, .28), vec3(0, .46, .46), .060, .006, t) * .85, WOOD, k.xzy); }   // roots that have grown round the stone
	vec3 f = fan(o, 6.); add(h, max(max(f.z - .235, dot(vec2(f.z, abs(o.y)), vec2(.80, .60)) - .29), -1.) * .9, GEM, o);
	add(h, tor(p - vec3(0, .22, 0), .130, .045), GOLD, p); add(h, tor(p - vec3(0, .12, 0), .125, .038), GOLD, p); add(h, tor(p - vec3(0, -.52, 0), .105, .036), GOLD, p);
	float s = sin((p.y + atan(p.x, p.z) * .0125) * 78.); add(h, cyl(p - vec3(0, -.22, 0), .112 + .010 * s, .22, .02) * .7, CLOTH, p); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == GEM) { a.c = HUE * HUE * .5; a.glow = HUE * HUE * (.22 + 1.7 * sst(.40, .68, fbm(q * 3.6 + 3.))) + .05; } if (m == CLOTH) { a.c = vec3(.20, .06, .36) * (.8 + .5 * noise(q * 20.)); } if (m == WOOD) { a.c *= vec3(.80, .72, .80); a.glow = HUE * .35 * exp(-max(length(p - vec3(0, .66, 0)) - .25, 0.) * 9.); } }
vec4 haze(vec3 p) { float r = length(p - vec3(0, .66, 0)); return vec4(HUE, 2.2 * exp(-r * r * 7.)); }
