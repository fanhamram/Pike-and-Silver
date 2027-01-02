// The flail of a farmer who has gone to war. It reaches further than it looks.
#define VIEW vec3(.10, .10, .0)
#define SHIFT vec2(.0, .0)
#define ZOOM .96
Hit map(vec3 p) {
	Hit h = none(); p.x += .06; vec3 a = vec3(.20, .72, 0); vec3 q = p - a; q.xy = rot(.62) * q.xy; add(h, cap(q, vec3(0, -2.6, 0), vec3(0, -.14, 0), .078, .070), WOOD, q); add(h, cyl(q - vec3(0, -.18, 0), .095, .20, .03), STEEL, q); add(h, torz(q - vec3(0, .07, 0), .070, .026), STEEL, q);
	vec3 l = p - vec3(.345, .775, 0); for (int i = 0; i < 3; i++) { vec3 k = p - vec3(.345 + .10 * float(i), .800 - .035 * float(i * i) - .02 * float(i), 0); k.xy = rot(-.9 - .35 * float(i)) * k.xy; vec3 m = i == 1 ? k.zyx : k; m.y -= clamp(m.y, -.035, .035); add(h, length(vec2(length(m.xy) - .046, m.z)) - .020, STEEL, k); }
	vec3 b = p - vec3(.665, .555, 0); b.xy = rot(.24) * b.xy; b.y = -b.y; add(h, cyl(b - vec3(0, .58, 0), .150, .52, .03), WOOD, b); add(h, torz(b - vec3(0, .02, 0), .055, .022), STEEL, b); add(h, cone(b - vec3(0, 1.17, 0), .09, .13, .01, .01), STEEL, b); add(h, cone((b - vec3(0, .09, 0)), .06, .10, .165, .01), STEEL, b);
	for (int i = 0; i < 4; i++) { vec3 r = b - vec3(0, .20 + .255 * float(i), 0); add(h, cyl(r, .172, .042, .015), STEEL, r); r.xz = rot(.3 * float(i)) * r.xz; vec3 f = fan(r, 7.); add(h, cap(f, vec3(0, 0, .15), vec3(0, 0, .345), .042, .006) * .9, STEEL, f.xzy); } vec3 f = fan(b, 6.); add(h, box(f - vec3(0, .58, .150), vec3(.018, .5, .014), .008), STEEL, f); return h;
}
void behind(vec2 u, inout vec3 c) { vec2 k = u - vec2(-.35, -.55); float v = .5 + fbm(vec3(length(k) * 9., atan(k.x, k.y), 3.)); c += (HUE * 1.3 + .05) * v * swipe(k, 1.52, -1.1, 1.35, .46); c += (HUE + .5) * swipe(k, 1.50, -.8, 1.35, .07); }
