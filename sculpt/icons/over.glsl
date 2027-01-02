//use drops.glsl
#define VIEW vec3(-.34, .12, .10)
#define HUE vec3(.95, .06, .07)
Hit map(vec3 p) {
	Hit h = none(); float r = length(p.xy); vec3 q = p; q.z += .30 * r * r; add(h, cyl(q.xzy, .84, .05, .02) * .8, IRON, q); add(h, torz(q, .86, .070) * .8, GOLD, q);
	vec3 s = fanz(q, 8.); add(h, ell(s - vec3(0, .86, .03), vec3(.055, .055, .085)) * .8, GOLD, q); float ray = ext(tri2(s.xy, vec2(-.085, .30), vec2(.085, .30), vec2(0, .74)), q.z - .05, .035, .01) * .7; add(h, ray, GOLD, s);
	add(h, torz(q - vec3(0, 0, .07), .335, .050) * .8, GOLD, q); vec3 k = p - vec3(0, -.30, .10); float ht = heart2(k.xy * 1.75) / 1.75; add(h, (smax(ht, abs(k.z) - .16, .16)) * .75, BLOOD, k);
	for (int i = 0; i < 4; i++) { float x = -.42 + .30 * float(i), y = -.52 - .20 * fract(float(i) * .37 + .2) - .1 * cos(x * 2.); vec3 d = p - vec3(x, y, .09 - .30 * (x * x + y * y)); add(h, smin(drop(d, .070), cap(d, vec3(0), vec3(0, .45, .06), .040, .018), .05) * .9, BLOOD, d); }
	return h;
}
