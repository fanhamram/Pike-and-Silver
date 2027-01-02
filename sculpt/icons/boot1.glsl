//use boots.glsl
#define VIEW vec3(-.42, .26, .10)
#define SHIFT vec2(.02, .10)
#define ZOOM 1.08
Hit map(vec3 p) {
	Hit h = none(); p.y -= .06; boot(h, p, .42, .30, LEATHER, HIDE); add(h, max(band(p, .36, .42, .30, .13, .045), -mouth(p, .42, .30)), LINEN, p);
	for (int i = 0; i < 4; i++) { float y = -.26 + .125 * float(i), x = .100 - .035 * float(i) + .15 * sst(.05, -.3, y); vec3 k = p - vec3(x, y, 0); add(h, cap(vec3(k.x, k.y - .30 * k.z, k.z), vec3(-.01, 0, -.13), vec3(-.01, 0, .13), .024, .024) * .9, ROPE, k); add(h, cap(vec3(k.x, k.y + .30 * k.z, k.z), vec3(-.01, 0, -.13), vec3(-.01, 0, .13), .024, .024) * .9, ROPE, k); }    // laced up the front
	return h;
}
