//use abilities/greenman.glsl
// Something in the bush has seen you.
#define VIEW vec3(.0, .05, .0)
#define ZOOM .98
Hit map(vec3 p) {
	Hit h = none(); for (int j = 0; j < 3; j++) { float n = j == 0 ? 11. : j == 1 ? 9. : 7., R = j == 0 ? .58 : j == 1 ? .44 : .33, z = -.25 + .22 * float(j); vec3 q = p; q.y *= 1. + .10 * float(j); float w = 2. * PI / n, a = atan(q.x, q.y) + .35 * float(j), i = floor(a / w + .5); a = a - i * w; float r = length(q.xy); vec3 k = vec3(r * sin(a), r * cos(a) - R, q.z - z); float s = hash(vec3(i + 20., float(j), 3.)); if (j == 2 && abs(q.y) < .0) { continue; } k.yz = rot(-.35) * k.yz; k.xy = rot((s - .5) * .7) * k.xy; add(h, autumn(k / .60, .22) * .60 * .8, LEAF + s * .999, k / .60); }
	add(h, ell(p - vec3(0, 0, -.35), vec3(.62, .55, .2)), HIDE, p); for (int i = 0; i < 2; i++) { float s = float(i) * 2. - 1.; vec3 e = p - vec3(.20 * s, .02, .06); e.xy = rot(-.38 * s) * e.xy; add(h, max(ell(e, vec3(.155, .085, .10)), e.y - .035) * .8, MAGIC, e); add(h, ell(e - vec3(.0, .065, .05), vec3(.19, .050, .09)), BARK, e.yxz * 2.); } return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { wood(m, q, p, a); if (m == HIDE) { a.c = vec3(.02, .012, .01); a.rough = 1.; } if (m == MAGIC) { float r = length(q.xy * vec2(1.5, .8)); a.c = vec3(.1); a.glow = mix(vec3(2., 1.3, .30), vec3(1.3, .45, .04), sst(.03, .13, r)) * sst(.020, .034, length(q.xy * vec2(1., .42))); } }
