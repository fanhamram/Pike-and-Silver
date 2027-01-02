//use abilities/wolfe.glsl
// Everybody stops to listen.
#define VIEW vec3(.0, .0, .0)
#define SHIFT vec2(-.24, -.26)
#define ZOOM .92
Hit map(vec3 p) { Hit h = none(); vec3 q = p; q.xy = rot(-.78) * q.xy; q = vec3(-q.z * .97 + q.x * .24, q.y, q.x * .97 + q.z * .24); wolf(h, q, .78); float d = cap(p, vec3(-.18, -.10, -.05), vec3(-.50, -1.30, -.1), .42, .56); float a = atan(p.x + .3, p.z); d -= .10 * (fbm(vec3(a * 5., p.y * 2.5 + p.x, p.z * 3.)) - .5) + .05 * abs(sin(a * 7. + p.y * 5.)); add(h, d * .6, FUR + .2, p); return h; }
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { beast(m, q, p, a); if (m > FUR && m < FUR + .4) { float v = fbm(vec3(p.x * 9., p.y * 3. + p.x * 3., p.z * 9.)); a.c = mix(vec3(.04, .036, .046), vec3(.20, .185, .19), v); a.rough = .8; a.metal = 0.; } }
void behind(vec2 u, inout vec3 c) { moon(u - vec2(-.46, .46), .46, c); }
void before(vec2 u, inout vec3 c) { vec2 k = u - vec2(.44, .18); float r = length(k), a = abs(atan(k.x - .5 * k.y, k.y + .5 * k.x) - 1.2); for (int i = 0; i < 3; i++) { float R = .34 + .24 * float(i), w = .060 + .012 * float(i); c += (HUE * 1.5 + .2) * (1.15 - .22 * float(i)) * sst(w, w * .15, abs(r - R)) * sst(.95, .45, a); } }
