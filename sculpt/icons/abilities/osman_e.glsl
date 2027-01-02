//use abilities/osman.glsl
// A swordsman, back on duty.
#define VIEW vec3(-.24, .02, .0)
#define SHIFT vec2(.0, -.20)
#define ZOOM .78
void kilij(inout Hit h, vec3 p) {   // a Turkish sabre, its hilt at (0,0) and its blade up, curving to the left and wide near the point
	float y = clamp(p.y, 0., 1.9), x = p.x + .20 * y * y * .62 - .10 * y; float w = .085 + .050 * sst(1.15, 1.35, y) - .135 * sst(1.45, 1.92, y); add(h, max(edge(x, p.z, max(w, .008), .035), max(-p.y, p.y - 1.88)) * .6, STEEL, p); add(h, box(p - vec3(0, -.03, 0), vec3(.22, .038, .055), .03), GOLD, p.yxz); float t; add(h, bez(p, vec3(0, -.05, 0), vec3(.0, -.32, 0), vec3(.14, -.46, 0), .065, .085, t), HIDE, p); add(h, length(p - vec3(.15, -.47, 0)) - .10, GOLD, p);
}
Hit map(vec3 p) { Hit h = none(); Hit k = none(); janissary(k, p * 1.16 - vec3(0, -.06, .0)); k.d /= 1.16; h = k; for (int i = 0; i < 2; i++) { float s = i == 0 ? 1. : -1.; vec3 q = (p - vec3(.80 * s, -.52, -.40 - .07 * s)) / 1.12; q.x *= s; q.xy = rot(-.70) * q.xy; kilij(h, vec3(-q.x, q.yz) * vec3(-1., 1., 1.)); } return h; }
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { dead(m, q, p, a); if (m == BONE) { sockets(q, a); } }
void behind(vec2 u, inout vec3 c) { float r = length(u - vec2(0, .1)); c += HUE * .35 * exp(-r * r * 2.); }
