//use hourglass.glsl
#define VIEW vec3(.30, .16, -.22)
#define ZOOM .93
Hit map(vec3 p) {
	Hit h = none(); frame(h, p * 1.12, STEEL, BRONZE); h.d /= 1.12; Hit s = none(); sand(s, p * 1.12, SAND); add(h, s.d / 1.12, s.m, s.q);
	vec3 q = p; q.xz = rot(.30) * q.xz; q.yz = rot(-.16) * q.yz; q.z -= .62; float r = length(q.xy); add(h, torz(q, .50, .048), GOLD, q); vec3 f = fanz(q, 4.); add(h, box(f - vec3(0, .46, 0), vec3(.030, .24, .030), .01), GOLD, f); add(h, torz(q, .235, .020), GOLD, q);     // a gunner's sight in front of it
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == SAND) { a.glow = vec3(.50, .22, .03) + vec3(.6, .32, .06) * sst(.45, .7, fbm(p * 7.)); } }
