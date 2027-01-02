float cuts(vec3 p) {   // how far from the edge of the plate: the neck, the arms and the hips
	vec3 q = vec3(abs(p.x), p.yz); return min(min(length((q - vec3(0, 1.06, 0)).xy * vec2(.95, 1.)) - .40, length((q - vec3(1.02, .44, 0)).xy * vec2(1., .74)) - .40), p.y + .84);
}
float torso(vec3 p, float fat) {
	vec3 q = p; float b = smin(ell(q - vec3(0, .22, 0), vec3(.80, .74, .46)), ell(q - vec3(0, -.34, 0), vec3(.60, .56, .38)), .25); b = smin(b, cone(q * vec3(1., 1., 1.4) - vec3(0, -.72, 0), .16, .76, .54, .02) * .7, .10);
	b -= .055 * sst(.24, .0, abs(q.x)) * sst(-.75, -.3, q.y) * sst(.85, .4, q.y) * step(0., q.z); return b - fat;     // with a ridge down the middle, to turn a blade
}
void plate(inout Hit h, vec3 p, float metal, float trim) {
	float c = cuts(p), b = torso(p, 0.); add(h, max(max(b, -b - .05), -c) * .7, metal, p); add(h, max(max(b - .030, -b - .07), max(-c, c - .065)) * .7, trim, p);
}
