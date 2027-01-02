// Her wagon: a bronze mortar, iron bombs, a grapnel, and no lead at all.
const float SHOT = 30., BORE = 31.;
void mortar(inout Hit h, vec3 p, float len) {   // a short fat barrel along y, its mouth at y = 0
	float r = length(p.xz), w = .40 + .10 * sst(-.34, -.02, p.y); float d = max(max(r - w, -(r - .30)), max(p.y, -p.y - len)); add(h, d * .8, BRONZE, p);
	add(h, tor(p - vec3(0, -.03, 0), .435, .075), BRONZE, p); add(h, tor(p - vec3(0, -.44, 0), .395, .050), BRONZE, p); add(h, tor(p - vec3(0, -.54, 0), .395, .034), BRONZE, p); add(h, max(r - .31, abs(p.y + .50) - .25), BORE, p);
	float t; vec3 q = vec3(p.x, p.y, abs(p.z) - .1); add(h, bez(vec3(p.x, p.y, p.z - .40), vec3(0, -.62, 0), vec3(0, -.80, .34), vec3(0, -1.06, 0), .065, .050, t), BRONZE, p);   // the dolphin it is carried by
}
void bomb(inout Hit h, vec3 p, float R) {   // the fuse hole is up
	add(h, length(p) - R, SHOT, p); add(h, tor(p, R * 1.0, R * .055), SHOT, p); add(h, cone(p - vec3(0, R * 1.05, 0), R * .16, R * .30, R * .24, .01), BRONZE, p);
}
void grapnel(inout Hit h, vec3 p) {   // its claws up, the rope's ring down
	add(h, cap(p, vec3(0, -.62, 0), vec3(0, .62, 0), .065, .095), STEEL, p.xyz); add(h, ell(p - vec3(0, .66, 0), vec3(.16, .15, .16)), STEEL, p); add(h, torz(p - vec3(0, -.76, 0), .135, .042), STEEL, p); add(h, cyl(p - vec3(0, .10, 0), .125, .085, .03), ROPE, p * 2.);
	vec3 q = fan(vec3(rot(.785) * p.xz, p.y).xzy, 4.); float t, d = bez(q, vec3(0, .66, .04), vec3(0, .98, .66), vec3(0, .22, .74), .095, .060, t); add(h, d, STEEL, q.xzy);
	vec3 k = q - vec3(0, .17, .745); k.yz = rot(.16) * k.yz; add(h, max(ext(tri2(k.xy, vec2(-.15, .17), vec2(.15, .17), vec2(0, -.30)), k.z, .050, .015), -1.) * .9, STEEL, k);
}
void forge(float m, vec3 q, inout Mat a) { if (m == SHOT) { a.c = mix(vec3(.10, .11, .14), vec3(.34, .36, .42), fbm(q * 4.)); a.metal = .75; a.rough = .40; a.bump = .008; } if (m == BORE) { a.c = vec3(.01); } if (m == BRONZE) { a.c *= vec3(1.25, 1.1, .9); } }
