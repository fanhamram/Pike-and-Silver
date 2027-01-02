//use skull.glsl
//use abilities/leshy.glsl
// Where the poisoned fell, something grows.
#define VIEW vec3(.34, .14, .06)
#define SHIFT vec2(-.02, -.12)
#define ZOOM .92
Hit map(vec3 p) {
	Hit h = none(); vec3 s = p - vec3(0, -.36, 0); s.yz = rot(.16) * s.yz; add(h, skull(s), BONE, s); mushroom(h, p - vec3(.02, .74, .0), .50, .70, .0); vec3 q = p - vec3(-.50, .36, .20); q.xy = rot(-.5) * q.xy; mushroom(h, q, .22, .36, .02); q = p - vec3(.52, .26, .26); q.xy = rot(.62) * q.xy; mushroom(h, q, .17, .30, .0);
	float r = length(p.xz - vec2(0, .0)); add(h, max(ell(p - vec3(0, .05, -.02), vec3(.44, .16, .46)) - .07 * fbm(p * 6.), -p.y - .2) * .7, HERB, p); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { mushy(m, q, p, a); if (m == BONE) { float e = length(vec3(abs(q.x), q.yz) - vec3(.185, .01, .26)); a.glow = HUE * 1.3 * sst(.16, .05, e); a.c *= mix(1., .3, sst(.20, .12, e)); a.c = mix(a.c, vec3(.10, .22, .06), .7 * sst(.48, .7, fbm(q * 3.5))); } if (m == HERB) { a.c *= .7; } }
