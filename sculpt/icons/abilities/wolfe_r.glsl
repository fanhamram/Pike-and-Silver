//use abilities/wolfe.glsl
// The moon, and what it does to him.
#define VIEW vec3(.30, .06, -.06)
#define SHIFT vec2(-.02, -.12)
#define ZOOM .96
Hit map(vec3 p) { Hit h = none(); wolf(h, p, .62); return h; }
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { beast(m, q, p, a); if (m == FLESH) { a.c *= .8; } }
void behind(vec2 u, inout vec3 c) { moon(u - vec2(.04, .22), .92, c); }
