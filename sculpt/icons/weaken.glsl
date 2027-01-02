//use skull.glsl
#define VIEW vec3(.24, .02, .08)
#define HUE vec3(.20, .56, .10)
#define SHIFT vec2(0, .0)
Hit map(vec3 p) {
	Hit h = none(); add(h, cyl(p - vec3(0, -.1, -.10), .050, 1.3, .01), WOOD, p); add(h, cyl((p - vec3(0, .50, -.02)).yxz, .045, .74, .02), WOOD, p.yxz); vec3 k = vec3(abs(p.x), p.yz); add(h, cap(k, vec3(.72, .50, -.02), vec3(.90, .50, -.02), .070, .004), IRON, k); add(h, tor((k - vec3(.66, .50, -.02)).yxz, .06, .03), GOLD, k);
	float wave = .055 * sin(p.x * 6. + p.y * 3.) * sst(.5, -.4, p.y), edge_ = -.66 + .18 * abs(p.x) * 1.4 + .13 * abs(fract(p.x * 3.3 + .25) - .5) * 2. + .05 * sin(p.x * 31.);   // torn along the bottom
	vec3 q = p; q.z -= wave + .03; float d = max(max(abs(p.x) - .58 - .02 * sin(p.y * 17.), p.y - .47), edge_ - p.y); d = max(d, -(length(p.xy - vec2(.38, -.20)) - .065)); d = max(d, -(length(p.xy - vec2(-.44, .05)) - .040)); add(h, ext(d, q.z, .016, .006) * .62, HIDE, q);
	vec3 s = (p - vec3(0, .74, .02)) / .46; add(h, skull(s) * .46, BONE, s); return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) {
	if (m == HIDE) {   // black cloth, a red border and a red hand
		a.bump = .003; a.rough = .95; a.c = vec3(.030, .026, .036) * (1. + 1.2 * (fbm(q * 5.) - .5)); vec2 u = p.xy - vec2(0, -.10); float f = length(u / vec2(1., 1.1)) - .145; f = min(f, seg2(u, vec2(-.11, .05), vec2(-.15, .28)) - .038); f = min(f, seg2(u, vec2(-.035, .1), vec2(-.045, .36)) - .040); f = min(f, seg2(u, vec2(.045, .1), vec2(.060, .345)) - .040); f = min(f, seg2(u, vec2(.11, .05), vec2(.155, .26)) - .036); f = min(f, seg2(u, vec2(.10, -.06), vec2(.26, .07)) - .042); f = min(f, max(abs(u.x) - .095, max(u.y, -u.y - .24)));
		f += .035 * (noise(vec3(u * 24., 1.)) - .4); f = min(f, .505 - abs(p.x)); f = min(f, abs(p.y - .37) - .030); a.c = mix(a.c, vec3(.50, .020, .020) * (.8 + .5 * noise(q * 20.)), sst(.014, -.006, f));
	}
	if (m == BONE) { vec3 k = vec3(abs(q.x), q.yz); float e = length((k - vec3(.185, .01, .36)) / vec3(.13, .12, .20)); a.glow += vec3(.34, .9, .16) * sst(1.1, .5, e) * 1.1; }
}
vec4 haze(vec3 p) { float v = fbm(vec3(p.x * 2., p.y * 2.4 - 2., p.z * 2. + 7.)); return vec4(HUE * vec3(.6, .8, .6), .9 * sst(.46, .72, v) * sst(1.1, .5, abs(p.x)) * sst(.05, -.3, p.z) * sst(.7, -.9, p.y)); }
