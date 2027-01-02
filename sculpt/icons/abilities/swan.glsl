// His pavise: a hollow ridge down the middle, a steel rim, a red border with gold on it, and on blue the swan above the chalice.
float pav2(vec2 p) { float w = .56 + .05 * p.y; return box2(vec2(p.x * .56 / w, p.y), vec2(.56, .98), .24) ; }
void pavise(inout Hit h, vec3 p) { float d = pav2(p.xy), z = p.z + .28 * p.x * p.x - .10 * sst(.20, .10, abs(p.x)); add(h, max(d, abs(z) - .050) * .75, PAPER, p); add(h, max(max(abs(d + .020) - .045, abs(z) - .080), -1e3) * .7, STEEL, p); }
float plume2(vec2 p, vec2 a, float ang, float l, float w) { vec2 q = rot(ang) * (p - a); q.y -= l * .5; return ell(vec3(q, 0), vec3(w, l * .5, 1.)); }
float bird(vec2 p) {   // about 1 wide, its breast at (0,0)
	float d = 1e3; for (int i = 0; i < 5; i++) { float f = float(i); d = min(d, plume2(p, vec2(-.05 - .010 * f, -.02), -(.28 + .30 * f), .50 - .03 * f, .058)); d = min(d, plume2(p, vec2(.09 + .010 * f, -.02), .28 + .30 * f, .50 - .03 * f, .058)); }
	d = min(d, ell(vec3(p - vec2(.02, -.08), 0), vec3(.125, .19, 1.))); d = min(d, ell(vec3(rot(.1) * (p - vec2(.02, -.27)), 0), vec3(.09, .14, 1.))); float t; d = min(d, bez(vec3(p, 0), vec3(.04, .02, 0), vec3(.15, .24, 0), vec3(.03, .34, 0), .055, .036, t)); return min(d, length(p - vec2(.010, .335)) - .055);
}
float cup(vec2 p) { float b = max(ell(vec3(p - vec2(0, .10), 0), vec3(.14, .17, 1.)), p.y - .11); b = min(b, box2(p - vec2(0, -.12), vec2(.022, .09), .01)); b = min(b, ell(vec3(p - vec2(0, -.10), 0), vec3(.045, .03, 1.))); return min(b, max(ell(vec3(p - vec2(0, -.23), 0), vec3(.11, .07, 1.)), -p.y - .23)); }
void arms(vec3 p, inout Mat a) {
	float d = pav2(p.xy), big = fbm(p * 3.); vec3 c = mix(vec3(.035, .16, .42), vec3(.07, .33, .68), .5 + .5 * p.y + .6 * (big - .5)); c *= 1. - .35 * sst(.16, .22, abs(p.x)) * sst(.30, .20, abs(p.x));
	float e = -d; c = mix(c, vec3(.45, .05, .03) * (.8 + .5 * big), sst(.205, .195, e)); float w = abs(sin(atan(p.x, p.y * .6) * 12.)) * .03; c = mix(c, vec3(.95, .62, .18), max(sst(.018, .008, abs(e - .205)), sst(.014, .004, abs(e - .135 - w + .015)))); 
	vec2 b = (p.xy - vec2(-.01, .18)) / .92; float s = bird(b); c = mix(c, vec3(.02, .05, .14), sst(.030, .012, s)); vec3 w2 = vec3(.95, .94, .90) * (.72 + .28 * sst(-.5, .5, sin(atan(b.x, b.y + .05) * 21.))); c = mix(c, w2, sst(.006, -.006, s)); c = mix(c, vec3(.95, .45, .05), sst(.006, -.004, tri2(b, vec2(-.03, .36), vec2(-.02, .30), vec2(-.13, .285)))); c = mix(c, vec3(.02), sst(.014, .006, length(b - vec2(.0, .345))));
	float g = cup(p.xy - vec2(0, -.50)); c = mix(c, vec3(.02, .05, .14), sst(.025, .010, g)); c = mix(c, vec3(1., .68, .22) * (.7 + .5 * sst(.05, -.08, p.x)), sst(.006, -.006, g)); a.c = pow(c, vec3(1.25)); a.rough = .45; a.bump = .002; a.glow = c * .05;
}
