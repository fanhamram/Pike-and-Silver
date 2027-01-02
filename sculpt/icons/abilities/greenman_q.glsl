//use abilities/greenman.glsl
// Thorns, and no way through.
#define VIEW vec3(.10, .14, .0)
#define SHIFT vec2(.0, -.02)
#define ZOOM .94
float thorn(vec3 p, vec3 a, vec3 b, vec3 c, float r, float seed, out float t) {
	float d = bez(p, a, b, c, r, r * .55, t); float n = 7., i = clamp(floor(t * n + .5), 0., n), k = i / n; vec3 o = mix(mix(a, b, k), mix(b, c, k), k), f = normalize(mix(b - a, c - b, k)), s = normalize(cross(f, vec3(sin(seed + i * 2.2), .3 * cos(i), cos(seed + i * 2.2)))); return min(d, cap(p, o, o + (s + f * .35) * .22, r * .8, .006));
}
Hit map(vec3 p) {
	Hit h = none(); float t; vec3 A[6]; A[0] = vec3(-1.15, -.75, .1); A[1] = vec3(-1.05, 1.15, -.1); A[2] = vec3(.15, .55, .2); add(h, thorn(p, A[0], A[1], A[2], .100, 1., t), VINE, vec3(p.x, t * 6., p.z)); add(h, thorn(p, vec3(.15, .55, .2), vec3(.95, .20, .3), vec3(.40, -.52, .3), .070, 2., t), VINE, vec3(p.x, t * 6., p.z));
	add(h, thorn(p, vec3(1.10, -.80, -.1), vec3(1.25, 1.10, .1), vec3(.10, .88, -.1), .095, 3., t), VINE, vec3(p.x, t * 6., p.z)); add(h, thorn(p, vec3(.10, .88, -.1), vec3(-.55, .70, -.1), vec3(-.50, .06, .1), .060, 4., t), VINE, vec3(p.x, t * 6., p.z)); add(h, thorn(p, vec3(-.60, -.95, .4), vec3(-.35, .45, .5), vec3(.90, -.10, .4), .085, 5., t), VINE, vec3(p.x, t * 6., p.z)); add(h, thorn(p, vec3(.85, -1.0, .35), vec3(.0, -.55, .6), vec3(-.95, .0, .3), .075, 6., t), VINE, vec3(p.x, t * 6., p.z));
	for (int i = 0; i < 5; i++) { float f = float(i); vec3 o = i == 0 ? vec3(-.80, .36, .18) : i == 1 ? vec3(.86, .42, .12) : i == 2 ? vec3(.02, -.06, .60) : i == 3 ? vec3(-.30, -.66, .58) : vec3(.62, -.62, .55); vec3 k = p - o; k.xy = rot(f * 1.9 + .6) * k.xy; k.yz = rot(-.3) * k.yz; add(h, autumn(k / .42, .25) * .42 * .8, LEAF + fract(f * .37 + .2), k / .42); }
	add(h, (p.y + .98 - .16 * (fbm(p * 4.) - .5)) * .6, HIDE, p * 2.); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { wood(m, q, p, a); if (m == VINE) { a.c *= 1.25; } if (m == HIDE) { a.rough = .95; } }
