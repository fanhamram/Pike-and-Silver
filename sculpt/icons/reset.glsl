//use hourglass.glsl
//use skull.glsl
#define VIEW vec3(.24, .12, -.16)
#define HUE vec3(.30, .16, .86)
#define SHINE .6
#define ZOOM .84
#define SHIFT vec2(-.02, -.10)
Hit map(vec3 p) {
	Hit h = none(); vec3 g = p * 1.16; g.xz = rot(.60) * g.xz; frame(h, g, IRON, BONE); h.d /= 1.16; Hit s = none(); sand(s, g, MAGIC); add(h, s.d / 1.16, s.m, s.q);
	vec3 k = (p - vec3(0, .02, .44)) / .46; add(h, skull(k) * .46, BONE, k);                                                     // death sits on the neck of it
	vec3 q = p; q.z += .46; q.xy = rot(-.42) * q.xy; float t; add(h, cyl(q - vec3(.10, -.10, 0), .046, 1.34, .02), WOOD, q); vec2 c = q.xy - vec2(.42, .58); float o = length(c) - .66, i = length(c - vec2(.10, -.16)) - .60; float bl = max(max(o, -i), -q.y + .62); bl = max(o, -i); bl = max(bl, .55 - q.y); add(h, max(bl, abs(q.z) - .012 - .10 * clamp(-o, 0., .3)) * .7, STEEL, q.yxz); add(h, cyl(q - vec3(.10, 1.13, 0), .075, .10, .02), GOLD, q);      // and the scythe behind
	return h;
}
void paint(float m, vec3 q, vec3 p, vec3 n, inout Mat a) { if (m == MAGIC) { a.c = HUE * .2; a.glow = vec3(.10, .9, .75) * (.25 + .8 * sst(.4, .7, fbm(p * 7.))); } if (m == BONE && length(p - vec3(0, .02, .46)) < .36) { vec3 k = vec3(abs(q.x), q.yz); a.glow += vec3(.10, .9, .75) * sst(1.1, .5, length((k - vec3(.185, .01, .36)) / vec3(.13, .12, .20))) * 1.1; } }
vec4 haze(vec3 p) { float v = fbm(vec3(p.x * 2.4, p.y * 2. - 2., p.z * 2. + 4.)); return vec4(HUE, 1.2 * sst(.46, .74, v) * sst(1.1, .4, length(p.xy)) * sst(.0, -.35, p.z)); }
