//use abilities/golem.glsl
// Both fists on the ground, and the ground giving up.
#define VIEW vec3(.0, .30, .0)
#define SHIFT vec2(.0, .05)
#define ZOOM .80
Hit map(vec3 p) {
	Hit h = none(); vec3 q = p - vec3(.0, -.18, .10), a = q + vec3(.66, .0, .0), b = q - vec3(.66, .0, .0); a.xy = rot(.13) * a.xy; b.xy = rot(-.13) * b.xy; b.x = -b.x; fist(h, a, 0.); fist(h, b, 4.); add(h, broken(p + vec3(0, .66, 0), 1.25) * .5, EARTH, p * 1.5); add(h, p.y + .90, MAGIC, p); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { clay(m, q, p, a); if (m == EARTH) { a.glow = HUE * .25 * sst(1.3, .2, length(p.xz)); } }
void behind(vec2 u, inout vec3 c) { for (int i = 0; i < 3; i++) { float f = float(i), r = length((u - vec2(0, -.30)) * vec2(1., 1.15)); c += (HUE * 1.1 + .12) * (1. - .22 * f) * sst(.20, .55, abs(u.x)) * sst(.050, .0, abs(r - .72 - .30 * f)); } }
void before(vec2 u, inout vec3 c) { vec2 k = (u - vec2(0, -.60)) * vec2(1., 2.9); float r = length(k); c += (HUE * 1.3 + .15) * sst(.11, .0, abs(r - 1.12)) * sst(.35, -.3, k.y); for (int i = 0; i < 2; i++) { vec2 e = u - vec2(i == 0 ? -.52 : .52, -.56); c += (HUE * 1.2 + .35) * .55 * burst(e * vec2(.9, 1.9), 13., .52, .26) * sst(.02, -.12, e.y) + HUE * .5 * exp(-dot(e * vec2(1.2, 2.8), e * vec2(1.2, 2.8)) * 6.); } clods(u, vec2(0, -.50), 0., c); }
