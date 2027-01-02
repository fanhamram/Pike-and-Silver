//use skull.glsl
// What is left of a janissary: a hand of bones, and a skull in the white felt cap with its brass plate.
float bones(vec3 p, float grip) {   // a right hand, its back toward you: wrist at (0,0), fingers up, about 1.1 tall. grip curls them
	float d = min(cap(p, vec3(-.07, -.9, 0), vec3(-.07, -.05, 0), .085, .075), cap(p, vec3(.09, -.9, .03), vec3(.07, -.05, .0), .060, .060)); d = smin(d, ell(p - vec3(0, .03, 0), vec3(.19, .11, .10)), .05);
	for (int i = 0; i < 4; i++) { float f = float(i) - 1.5, l = 1. - .06 * f * f - .03 * f; vec3 a = vec3(.085 * f, .06, 0), b = vec3(.145 * f, .44 * l, .0), e = vec3(.200 * f, .44 * l + .30 * l * cos(grip), .30 * l * sin(grip)), g = e + .22 * l * vec3(.05 * f, cos(grip * 2.1), sin(grip * 2.1)), k = g + .17 * l * vec3(.0, cos(grip * 3.), sin(grip * 3.));
		float s = min(min(cap(p, a, b, .048, .050), cap(p, b, e, .050, .044)), min(cap(p, e, g, .044, .038), cap(p, g, k, .040, .018))); s = smin(s, length(p - b) - .070, .04); s = smin(s, length(p - e) - .060, .04); s = smin(s, length(p - g) - .050, .04); d = smin(d, s, .015); }
	vec3 t0 = vec3(-.14, .05, .02), t1 = vec3(-.36, .26, .08), t2 = vec3(-.50, .48, .08 + .16 * grip), t3 = vec3(-.50 + .10 * grip, .66, .08 + .26 * grip); float s = min(min(cap(p, t0, t1, .055, .050), cap(p, t1, t2, .050, .042)), cap(p, t2, t3, .042, .018)); s = smin(s, length(p - t1) - .068, .04); s = smin(s, length(p - t2) - .056, .04); return min(d, s) * .85;
}
void janissary(inout Hit h, vec3 p) {   // the skull as it is, the cap above it
	add(h, skull(p), BONE, p); vec3 q = p - vec3(0, .48, -.10); float y = clamp((q.y + .15) / 1.0, 0., 1.); vec2 r = vec2(mix(.50, .40, y), mix(.54, .36, y)); float c = (length(vec2(q.x / r.x, (q.z + .10 * y) / r.y)) - 1.) * .38; c = smax(c, max(-q.y - .12 - .18 * q.z, q.y - .84), .08) - .010 * sin(q.x * 11. + q.y * 3.); add(h, c * .8, LINEN, q);
	vec3 f = q - vec3(0, .74, -.18); float t, b = bez(f, vec3(0, -.06, .12), vec3(0, .34, -.10), vec3(0, -.60, -.52), .0, .0, t); add(h, (length(vec2(max(abs(q.x) - .36 - .05 * t, 0.), max(b - .02, 0.))) - .05) * .8, LINEN, q);
	float band = max(c - .030, abs(q.y + .10 + .18 * q.z) - .085); add(h, band * .8, CLOTH, q); add(h, max(c - .050, length((q.xy - vec2(0, .22)) * vec2(1.25, .70)) - .17 + .5 * step(q.z, 0.)) * .7, GOLD, q); add(h, ell(q - vec3(0, .20, .50 - .05), vec3(.06, .085, .06)), MAGIC, q);
}
void dead(float m, vec3 q, vec3 p, inout Mat a) { if (m == BONE) { a.c *= mix(vec3(1), vec3(.55, .50, .42), sst(.45, .7, fbm(q * 4.))); } if (m == HIDE) { a.rough = .95; } if (m == LINEN) { a.c *= mix(vec3(1), vec3(.72, .64, .52), sst(.48, .72, fbm(q * 2.4))); } }
void sockets(vec3 q, inout Mat a) { float e = length(vec3(abs(q.x), q.yz) - vec3(.185, .01, .26)); a.glow += (HUE * 1.4 + .15) * sst(.15, .05, e); a.c *= mix(1., .25, sst(.20, .12, e)); }
