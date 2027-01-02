// His workshop: blued barrels with a brass mouth, clock wheels, lead balls.
const float BLUED = 30., BALL = 31.;
float cog2(vec2 p, float R, float n, float tooth) {   // a wheel with teeth and five spokes
	float r = length(p), a = atan(p.x, p.y); float d = (r - R - tooth * sst(-.35, .35, cos(a * n))) * .8; float w = 2. * PI / 5., q = abs(mod(a + w * .5, w) - w * .5) * r; float gap = max(max(r - R * .76, R * .36 - r), R * .11 - (w * .5 * r - q)); return max(d, -gap);
}
void trumpet(inout Hit h, vec3 p, float len) {   // a barrel along y, its mouth at y = 0
	float r = length(p.xz), a = atan(p.x, p.z), oct = r * cos(mod(a + PI / 8., PI / 4.) - PI / 8.); float d = max(oct - .135, max(p.y + .16, -p.y - len)); add(h, d * .9, BLUED, p);
	float flare = .140 + .150 * pow(sst(-.34, .04, p.y), 1.6); d = max(abs(r - flare + .02) - .030, max(p.y, -p.y - .34)); add(h, d * .6, GOLD, p); add(h, tor(p, .275, .042), GOLD, p); add(h, max(r - .13, abs(p.y + .24) - .12), HIDE, p);
	for (int i = 0; i < 3; i++) { float y = -.42 - .42 * float(i); if (-y < len) { add(h, cyl(p - vec3(0, y, 0), .170, .045, .02), GOLD, p); } }
}
void forge(float m, vec3 q, inout Mat a) { if (m == BLUED) { a.c = mix(vec3(.05, .09, .20), vec3(.16, .26, .46), fbm(q * vec3(6., 2., 6.))); a.metal = .9; a.rough = .28; a.bump = .002; } if (m == BALL) { a.c = vec3(.60, .63, .70); a.metal = .85; a.rough = .30; a.bump = .004; } if (m == HIDE) { a.c = vec3(.01); } }
