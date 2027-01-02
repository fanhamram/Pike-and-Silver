//use abilities/swan.glsl
// The pavise, coming at you edge first.
#define VIEW vec3(.72, .08, -.16)
#define SHIFT vec2(-.16, .0)
#define ZOOM .88
Hit map(vec3 p) { Hit h = none(); pavise(h, p); return h; }
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == PAPER) { arms(p, a); if (p.z < -.1 && n.z < 0.) { a.c = vec3(.2, .1, .05); } } }
void behind(vec2 u, inout vec3 c) { for (int i = 0; i < 8; i++) { float f = float(i), y = -.85 + .24 * f; c += (HUE * 1.1 + .05) * streak(u, vec2(-.2, y), vec2(-1.4, y - .05), .06); } }
void before(vec2 u, inout vec3 c) { vec2 k = u - vec2(.80, .10); vec3 w = HUE * 1.2 + .5; c += w * burst(rot(.2) * k, 11., .56, .13) + vec3(1.4) * burst(rot(.5) * k, 9., .28, .08) + HUE * .8 * exp(-dot(k, k) * 11.); float r = length(k * vec2(1.9, 1.)); c += w * .9 * sst(.05, .0, abs(r - .70)) * sst(-.15, .15, k.x); c += w * .6 * sst(.04, .0, abs(r - .92)) * sst(.0, .25, k.x); }
